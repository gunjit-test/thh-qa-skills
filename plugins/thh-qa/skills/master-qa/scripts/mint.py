"""Mint a login token for a LOCAL test user without a real login (THH backend).

How THH auth works: a JWT (HS256, JWT_SECRET_KEY) is only valid while a matching login_logs row
(token_hash = sha256(token), status = 1) exists. A normal web login revokes the user's other web
sessions, so this script inserts its own row tagged as an extension-class session
("thh-extension/master-qa"). Web logins and the user's own browser sessions stay alive.

Usage:
  python mint.py --config ~/.claude/thh-qa/project.yaml --user 22            # prints the token
  python mint.py --config ~/.claude/thh-qa/project.yaml --user 22 --hours 4  # shorter lifetime
  python mint.py --config ~/.claude/thh-qa/project.yaml --revoke             # end every master-qa session
Use the token as:  Authorization: Bearer <token>   (bearer requests need no X-CSRF header)

Refuses: forbidden users/companies from config, THH staff/admins (user_type 3 or is_staff),
any env whose mode is not `full`, and any DB host that is not local.
"""
import argparse
import hashlib
import os
import re
import secrets
import sys
from datetime import datetime, timedelta, timezone

import jwt
import pymysql
import yaml

TAG = "thh-extension/master-qa"
THH_ADMIN_TYPE = 3


def load_env(path):
    env = {}
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^\s*([A-Z_][A-Z0-9_]*)\s*=\s*(.*)$", line)
        if m:
            env[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return env


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--env", default="local")
    ap.add_argument("--user", type=int)
    ap.add_argument("--hours", type=float, default=12)
    ap.add_argument("--revoke", action="store_true", help="set status=0 on every master-qa session")
    a = ap.parse_args()

    a.config = os.path.expanduser(a.config)
    cfg = yaml.safe_load(open(a.config, encoding="utf-8"))
    envcfg = (cfg.get("envs") or {}).get(a.env) or {}
    if envcfg.get("mode") != "full":
        sys.exit(f"Refused: env '{a.env}' mode is {envcfg.get('mode')!r}, minting needs 'full'.")

    backend = cfg["repos"]["backend"]["path"]
    env = load_env(os.path.join(backend, ".env"))
    host = env.get("MYSQL_HOST", "localhost")
    if host not in ("localhost", "127.0.0.1"):
        sys.exit(f"Refused: MYSQL_HOST={host} is not local.")
    if env.get("APP_ENV", "development") != "development" and not env.get("JWT_SECRET_KEY"):
        sys.exit("Refused: no JWT_SECRET_KEY outside development.")
    secret = env.get("JWT_SECRET_KEY") or "jwt-secret-key"   # same dev fallback as jwt_utils.py

    conn = pymysql.connect(host=host, port=int(env.get("MYSQL_PORT", 3306)), user=env["MYSQL_USER"],
                           password=env.get("MYSQL_PASSWORD", ""), database=env["MYSQL_DB"])
    try:
        with conn.cursor() as cur:
            if a.revoke:
                n = cur.execute("UPDATE login_logs SET status=0 WHERE browser=%s AND status=1", (TAG,))
                conn.commit()
                print(f"Revoked {n} master-qa session(s).")
                return
            if not a.user:
                sys.exit("--user is required")

            forb = cfg.get("forbidden") or {}
            if a.user in (forb.get("user_ids") or []):
                sys.exit(f"Refused: user {a.user} is forbidden in config.")
            cur.execute("SELECT id, email, user_type, COALESCE(is_staff,0) FROM users WHERE id=%s", (a.user,))
            row = cur.fetchone()
            if not row:
                sys.exit(f"No user {a.user}.")
            _, email, user_type, is_staff = row
            if int(user_type or 0) == THH_ADMIN_TYPE or int(is_staff):
                sys.exit(f"Refused: user {a.user} is THH staff/admin (raw insert would skip the admin guard).")
            domains = forb.get("emails_domains") or []
            cur.execute("SELECT company_id FROM company_user_mapping WHERE user_id=%s", (a.user,))
            companies = [r[0] for r in cur.fetchall()]
            if set(companies) & set(forb.get("company_ids") or []):
                sys.exit(f"Refused: user {a.user} belongs to a forbidden company {companies}.")

            now = datetime.now(timezone.utc)
            ts = int(now.timestamp())
            payload = {"user_id": a.user, "iat": ts, "jti": secrets.token_urlsafe(16), "auth_at": ts,
                       "exp": int((now + timedelta(hours=a.hours)).timestamp())}
            token = jwt.encode(payload, secret, algorithm="HS256")
            if isinstance(token, bytes):
                token = token.decode()
            cur.execute("INSERT INTO login_logs (user_id, browser, token_hash, status) VALUES (%s, %s, %s, 1)",
                        (a.user, TAG, hashlib.sha256(token.encode()).hexdigest()))
            conn.commit()
    finally:
        conn.close()

    note = "  (staff-domain email - never send mail to it)" if any(str(email).endswith(d) for d in domains) else ""
    print(token)
    print(f"# user {a.user} companies {companies}, expires in {a.hours}h, revoke with --revoke{note}", file=sys.stderr)


if __name__ == "__main__":
    main()
