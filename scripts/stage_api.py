"""Build an allowlisted Vercel source directory, excluding local configuration."""

from pathlib import Path
from shutil import copyfile
import json

root = Path(__file__).resolve().parents[1]
stage = root / ".api-stage"
stage.mkdir(exist_ok=True)
files = [
    *root.glob("backend/*.py"),
    *root.glob("prompts/*.md"),
    root / "evaluation/results/comparison.json",
]
for source in files:
    target = stage / source.relative_to(root)
    target.parent.mkdir(exist_ok=True, parents=True)
    copyfile(source, target)
(stage / "index.py").write_text("from backend.main import app\n")
(stage / ".python-version").write_text("3.12\n")
(stage / "vercel.json").write_text(
    json.dumps(
        {
            "framework": "fastapi",
            "functions": {
                "index.py": {
                    "maxDuration": 180,
                    "includeFiles": "{prompts/*.md,evaluation/results/comparison.json}",
                }
            },
        }
    )
)
packages = {
    "fastapi",
    "langgraph",
    "openai",
    "psycopg",
    "psycopg-binary",
    "phonenumbers",
    "python-dotenv",
    "pydantic",
}
(stage / "requirements.txt").write_text(
    "\n".join(
        x
        for x in (root / "backend/requirements.lock").read_text().splitlines()
        if x.split("==")[0] in packages
    )
)
allowed = {p.relative_to(root).as_posix() for p in files} | {
    "index.py",
    "vercel.json",
    "requirements.txt",
    ".python-version",
}
if any(
    p.is_file()
    and p.relative_to(stage).as_posix() not in allowed
    and ".vercel" not in p.parts
    for p in stage.rglob("*")
):
    raise SystemExit("Unexpected files in staging directory")
