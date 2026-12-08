"""Fire N identical HTTP requests at the same instant to expose double-submit / race bugs.

Usage:
  python race.py --url URL --method POST --token TOKEN --json body.json --n 5
Then check the oracle yourself (balance changed once, one row created, one charge).
Only run against an env whose config mode is `full`.
"""
import argparse
import json
import threading
import time

import requests


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--method", default="POST")
    ap.add_argument("--token", default="")
    ap.add_argument("--json", help="path to a JSON body file")
    ap.add_argument("--n", type=int, default=5)
    args = ap.parse_args()

    body = json.load(open(args.json, encoding="utf-8")) if args.json else None
    headers = {"Authorization": f"Bearer {args.token}"} if args.token else {}
    barrier = threading.Barrier(args.n)
    results = [None] * args.n

    def fire(i):
        barrier.wait()
        t0 = time.perf_counter()
        try:
            r = requests.request(args.method, args.url, json=body, headers=headers, timeout=60)
            results[i] = (r.status_code, round((time.perf_counter() - t0) * 1000), r.text[:200])
        except Exception as e:  # report, do not hide
            results[i] = ("ERR", round((time.perf_counter() - t0) * 1000), repr(e)[:200])

    threads = [threading.Thread(target=fire, args=(i,)) for i in range(args.n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    for i, (status, ms, text) in enumerate(results):
        print(f"#{i} {status} {ms}ms {text}")
    ok = sum(1 for s, _, _ in results if isinstance(s, int) and s < 300)
    print(f"\n{ok}/{args.n} succeeded. For one-time / paid actions, expected exactly 1.")


if __name__ == "__main__":
    main()
