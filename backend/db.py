import os, uuid
from contextlib import contextmanager
from pathlib import Path
import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from dotenv import load_dotenv

load_dotenv()
root = Path(__file__).resolve().parents[1]


def uid():
    return uuid.uuid4().hex


@contextmanager
def tx(url=None, *, isolated_schema=False):
    with psycopg.connect(
        url or os.environ["DATABASE_URL"],
        row_factory=dict_row,
        prepare_threshold=None,
        connect_timeout=5,
    ) as c:
        c.execute("set local time zone 'UTC'")
        if os.getenv("SERVERLESS") == "1":
            c.execute("set local lock_timeout='6s'")
            c.execute("set local statement_timeout='10s'")
            c.execute("set local idle_in_transaction_session_timeout='55s'")
        if not isolated_schema:
            c.execute("select pg_advisory_xact_lock(718272)")
        yield c


def rows(c, t, lead=None):
    return c.execute(
        f"select * from {t}"
        + (" where lead=%s" if lead else "")
        + " order by created,id",
        (lead,) if lead else (),
    ).fetchall()


def get(c, t, k):
    r = c.execute(f"select data from {t} where id=%s", (k,)).fetchone()
    return r["data"] if r else None


def put(c, t, l, d, k=None):
    k = k or uid()
    if t == "leads":
        c.execute(
            "insert into leads values(%s,%s) on conflict(id) do update set data=excluded.data,updated=clock_timestamp()",
            (l, Jsonb(d)),
        )
    else:
        c.execute(
            f"insert into {t}(id,lead,data,created) values(%s,%s,%s,clock_timestamp()) on conflict(id) do update set data=excluded.data,updated=clock_timestamp()",
            (k, l, Jsonb(d)),
        )
    return k


if __name__ == "__main__":
    with tx() as c:
        c.execute((root / "supabase/migrations/001.sql").read_text())
