"""Run one SELECT against a MySQL DB inside a READ ONLY transaction, with PII masking.

Usage:
  python db_readonly.py --host H --user U --password P --db D --sql "SELECT id, email FROM users LIMIT 5"
Refuses anything that is not a single SELECT/SHOW/EXPLAIN. Masks emails and phone-like values.
"""
import argparse
import re

import pymysql

ALLOWED = re.compile(r"^\s*(select|show|explain|with)\b", re.I)
EMAIL = re.compile(r"([A-Za-z0-9._%+-])[A-Za-z0-9._%+-]*(@[A-Za-z0-9.-]+)")
PHONE = re.compile(r"\+?\d[\d\s-]{7,}\d")


def mask(v):
    if not isinstance(v, str):
        return v
    v = EMAIL.sub(r"\1***\2", v)
    return PHONE.sub(lambda m: m.group(0)[:3] + "****", v)


def main():
    ap = argparse.ArgumentParser()
    for k in ("host", "user", "password", "db", "sql"):
        ap.add_argument(f"--{k}", required=True)
    ap.add_argument("--port", type=int, default=3306)
    ap.add_argument("--no-mask", action="store_true")
    a = ap.parse_args()

    if not ALLOWED.match(a.sql) or ";" in a.sql.strip().rstrip(";"):
        raise SystemExit("Refused: only a single SELECT/SHOW/EXPLAIN/WITH statement is allowed.")

    conn = pymysql.connect(host=a.host, port=a.port, user=a.user, password=a.password, database=a.db)
    try:
        with conn.cursor() as cur:
            cur.execute("SET SESSION TRANSACTION READ ONLY")
            cur.execute("START TRANSACTION READ ONLY")
            cur.execute(a.sql)
            cols = [d[0] for d in cur.description or []]
            rows = cur.fetchall()
            conn.rollback()
    finally:
        conn.close()

    print("\t".join(cols))
    for r in rows:
        print("\t".join(str(c if a.no_mask else mask(c)) for c in r))
    print(f"\n{len(rows)} row(s). Query: {a.sql}")


if __name__ == "__main__":
    main()
