"""Automate the checkable part of safety/env-guardrails.md. Prints PASS/WARN/FAIL per item.

Usage:
  python preflight.py --config ~/.claude/thh-qa/project.yaml --env local
Exit code 1 if any FAIL. Items that need human judgment are printed as MANUAL.
"""
import argparse
import os
import shutil
import subprocess
import sys

import yaml

results = []


def rec(item, status, note=""):
    results.append((item, status, note))


def sha(path):
    try:
        return subprocess.check_output(["git", "-C", path, "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--env", default="local")
    a = ap.parse_args()
    a.config = os.path.expanduser(a.config)
    cfg = yaml.safe_load(open(a.config, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.config))

    # P1 SHAs
    for name, repo in (cfg.get("repos") or {}).items():
        s = sha(os.path.normpath(os.path.join(base, repo["path"])))
        rec(f"P1 {name} SHA", "PASS" if s else "FAIL", s or "not a git repo / path wrong")

    # P2 env mode
    env = (cfg.get("envs") or {}).get(a.env)
    if not env:
        rec("P2 env", "FAIL", f"env '{a.env}' not in config")
    else:
        mode = env.get("mode")
        rec("P2 env mode", "FAIL" if mode == "forbidden" else "PASS", mode)
        if mode == "read_only":
            rec("P3 read-only enforced", "MANUAL", "use scripts/db_readonly.py and GET only")

    # P4-P7 outbound
    out = cfg.get("outbound") or {}
    for key, item in (("email", "P4"), ("payments", "P5"), ("messaging", "P6")):
        v = str(out.get(key, "unset"))
        rec(f"{item} {key}", "FAIL" if v == "live" else ("WARN" if v == "unset" else "PASS"), v)
    for var in ("SMTP_HOST", "AWS_SES_REGION", "TELEGRAM_BOT_TOKEN", "SLACK_WEBHOOK_URL"):
        if os.environ.get(var):
            rec(f"P4/P6 env var {var}", "WARN", "set in this shell - confirm it points at a sink/test")
    rec("P7 analytics", "PASS" if str(out.get("analytics")) in ("blocked", "off") else "WARN", str(out.get("analytics")))
    rec("P8 paid calls", "MANUAL", f"llm={out.get('llm')}; estimate spend before bulk runs")

    # P9-P10
    forb = cfg.get("forbidden") or {}
    rec("P9 forbidden ids", "PASS" if any(forb.values()) else "WARN", str(forb))
    prefix = (cfg.get("fixtures") or {}).get("seed_prefix")
    rec("P10 seed prefix", "PASS" if prefix else "FAIL", str(prefix))

    # P11 timezone
    tz = (env or {}).get("timezone")
    rec("P11 DB timezone", "PASS" if tz == "UTC" else "WARN", f"{tz} (non-UTC hides naive datetime bugs)")

    # P12-P13
    br = cfg.get("browser") or {}
    rec("P12 browser profile", "PASS" if br.get("profile") else "WARN",
        f"driver={br.get('driver')} profile={br.get('profile')} - one login per profile at a time")
    rec("P13 workers running", "MANUAL", "list email/queue/cron workers and their state")

    # P14 resources
    du = shutil.disk_usage(base)
    rec("P14 disk free", "PASS" if du.free > 5e9 else "WARN", f"{du.free / 1e9:.1f} GB")
    try:
        import psutil
        free = psutil.virtual_memory().available / 1e9
        rec("P14 RAM free", "PASS" if free > 3 else "WARN", f"{free:.1f} GB; reduce parallel agents if low")
    except ImportError:
        rec("P14 RAM free", "MANUAL", "pip install psutil to check")

    for item, status, note in results:
        print(f"{status:7} {item:28} {note}")
    sys.exit(1 if any(s == "FAIL" for _, s, _ in results) else 0)


if __name__ == "__main__":
    main()
