"""Inspect reachable Git blobs and index without printing secret matches."""

from pathlib import Path
import subprocess, re
from dotenv import dotenv_values

root = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(
        ["git", "-c", "safe.directory=" + root.as_posix(), *args], cwd=root
    )


private = dotenv_values(root / ".env")
known = [
    s.encode()
    for k, s in private.items()
    if k in ("API_TOKEN", "DATABASE_URL", "EVAL_DATABASE_URL", "OPENAI_API_KEY")
    and s
    and len(s) > 15
]
pattern = re.compile(
    rb"sk-[a-zA-Z0-9_-]{30,}|gh[pousr]_[a-zA-Z0-9]{30,}|github_pat_[\w]{30,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|eyJ[\w-]{15,}\.[\w-]{15,}\.[\w-]{15,}"
)
objects = {}
for row in git("rev-list", "--objects", "--all", "--reflog").decode().splitlines():
    oid, _, path = row.partition(" ")
    objects[oid] = path
for row in git("ls-files", "-s").decode().splitlines():
    meta, path = row.split("\t", 1)
    objects[meta.split()[1]] = path
bad = 0
for oid, path in objects.items():
    if re.search(
        r"(^|/)(\.env(?!\.example$)(\.|$)|\.pgdata/|.*\.(db|pem|key|sqlite)$)", path
    ):
        print("private path in object", oid)
        bad += 1
    data = git("cat-file", "-p", oid)
    if pattern.search(data) or any(x in data for x in known):
        print("possible credential in object", oid)
        bad += 1
print(len(objects), "objects checked;", bad, "findings")
raise SystemExit(bool(bad))
