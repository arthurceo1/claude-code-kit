"""Shared storage for the three tools: append-only JSON lines, one lock, UTC dates. Standard library only."""
import contextlib
import datetime as dt
import fcntl
import json
import os
import pathlib
import subprocess
import sys

HOME = pathlib.Path(os.environ.get("AGENT_SYSTEM_HOME", "~/.claude/agent-system")).expanduser()


def now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def parse(text):
    return dt.datetime.fromisoformat(text)


@contextlib.contextmanager
def locked(name):
    """Hold this around every read-then-write: two sessions never work from the same stale read."""
    HOME.mkdir(parents=True, exist_ok=True)
    with open(HOME / f".{name}.lock", "w") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def events(name):
    path = HOME / f"{name}.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").split("\n") if line.strip()]


def notify(text):
    """Desktop notification, best effort: the file or the log stays the reference."""
    mac = ["osascript", "-e", "on run argv", "-e", 'display notification (item 1 of argv) with title "Agents"',
           "-e", "end run", text]
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        subprocess.run(mac if sys.platform == "darwin" else ["notify-send", "Agents", text],
                       capture_output=True, timeout=10)


def append(name, event):
    event = {"at": now().isoformat(), **event}
    with open(HOME / f"{name}.jsonl", "a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False) + "\n")
    return event
