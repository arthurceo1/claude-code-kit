#!/usr/bin/env python3
"""Every mistake becomes a rule, and a rule counts only once a command has proven it.

  errors.py add --what "..." --cause "..." --rule "..." --family short-key [--where FILE]
  errors.py prove ID --command "npm test -- guard"    runs it; recorded only if it exits 0
  errors.py replay                                    reruns every proven control (weekly)
  errors.py report                                    unproven rules, overdue rules, repeated families

A family that comes back means the previous rule did not hold: change the design, do not add a second sentence.
"""
import argparse
import collections
import datetime as dt
import os
import subprocess
import sys

import store

REVIEW_DAYS = 30
TIMEOUT_S = 240


def load():
    rules = {}
    for event in store.events("errors"):
        if event["kind"] == "add":
            rules[event["id"]] = {**event, "command": None}
        elif event["kind"] == "prove":
            rules[event["id"]].update(command=event["command"], cwd=event["cwd"], review=event["review"])
    return rules


def run(command, cwd):
    try:
        return subprocess.run(command, shell=True, cwd=cwd, timeout=TIMEOUT_S, capture_output=True).returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        return False


def review_date():
    return (store.now() + dt.timedelta(days=REVIEW_DAYS)).isoformat()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="action", required=True)
    add = sub.add_parser("add")
    for name in ("what", "cause", "rule", "family"):
        add.add_argument(f"--{name}", required=True)
    add.add_argument("--where", default="to write")
    prove = sub.add_parser("prove")
    prove.add_argument("id", type=int)
    prove.add_argument("--command", required=True)
    prove.add_argument("--cwd", default=".")
    sub.add_parser("replay")
    sub.add_parser("report")
    args = parser.parse_args(argv)

    if args.action == "add":
        with store.locked("errors"):
            rules = load()
            repeated = [r["id"] for r in rules.values() if r["family"] == args.family]
            number = max(rules, default=0) + 1
            store.append("errors", {"kind": "add", "id": number, "what": args.what, "cause": args.cause,
                                    "rule": args.rule, "family": args.family, "where": args.where,
                                    "review": review_date()})
        print(f"error {number} recorded, rule not proven yet")
        if repeated:
            print(f"REPEATED: family '{args.family}' already has {repeated}. Change the design, not the wording.")
        return 0

    rules = load()
    if args.action == "prove":
        if args.id not in rules:
            print(f"unknown error {args.id}")
            return 2
        cwd = os.path.abspath(args.cwd)
        if not run(args.command, cwd):
            print("RED: the command failed, nothing recorded")
            return 1
        with store.locked("errors"):
            store.append("errors", {"kind": "prove", "id": args.id, "command": args.command, "cwd": cwd,
                                    "review": review_date()})
        print(f"rule {args.id} proven, next review {review_date()[:10]}")
        return 0

    if args.action == "replay":
        red = [r["id"] for r in rules.values() if r["command"] and not run(r["command"], r["cwd"])]
        print(f"replayed {sum(bool(r['command']) for r in rules.values())}, red: {red or 'none'}")
        return 1 if red else 0

    today = store.now()
    print("unproven:", [(r["id"], r["rule"]) for r in rules.values() if not r["command"]] or "none")
    print("overdue:", [r["id"] for r in rules.values() if store.parse(r["review"]) < today] or "none")
    families = collections.Counter(r["family"] for r in rules.values())
    print("repeated families:", {f: n for f, n in families.items() if n > 1} or "none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
