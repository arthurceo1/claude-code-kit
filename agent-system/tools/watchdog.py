#!/usr/bin/env python3
"""Silence is a failure: alert when a scheduled job stops talking or when its last line is an error.

  watchdog.py REGISTRY.json      exit 1 if anything is wrong, plus a notification and inbox/ALERT-watchdog.md

REGISTRY.json: [{"name": "wake", "log": "~/.claude/agent-system/wake-OWNER-REPO.log", "max_silence_hours": 1}]
Schedule it once a day, and look at it yourself once a week: nobody watches the watchdog.
"""
import json
import pathlib
import sys
import time

import store


def problem(job):
    path = pathlib.Path(job["log"]).expanduser()
    try:
        hours = (time.time() - path.stat().st_mtime) / 3600
        lines = path.read_text(encoding="utf-8", errors="replace").strip().splitlines()
    except OSError:
        return "log cannot be read"
    if hours > job["max_silence_hours"]:
        return f"silent for {hours:.1f} h"
    if not lines:
        return "empty log"
    return f"last line is an error: {lines[-1][:120]}" if "ERROR" in lines[-1] else None


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    try:
        jobs = json.loads(pathlib.Path(argv[1]).expanduser().read_text(encoding="utf-8"))
        problems = [f"{job['name']}: {found}" for job in jobs if (found := problem(job))]
        if not jobs:
            problems = ["the registry is empty"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        jobs, problems = [], [f"the registry cannot be read ({type(error).__name__})"]
    alert = store.HOME / "inbox" / "ALERT-watchdog.md"
    alert.parent.mkdir(parents=True, exist_ok=True)
    if problems:
        alert.write_text("\n".join(problems) + "\n", encoding="utf-8")
        store.notify("; ".join(problems)[:200])
    elif alert.exists():
        alert.unlink()
    line = f"{store.now().isoformat()} {len(jobs)} jobs checked, {len(problems)} problems {problems or ''}".rstrip()
    print(line)
    with open(store.HOME / "watchdog.log", "a", encoding="utf-8") as handle:
        handle.write(line + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
