#!/usr/bin/env python3
"""Compaction reminder for all Claude Code sessions (Stop hook).

Why (measured on 2026-09-22):
  With the context window at 1 million, automatic compaction only kicks in
  around 950k, versus ~180k back when the window was 200k. The safety net still
  exists, but 5 times higher. Measured result on the sessions measured: 6
  conversations were running between 805k and 986k with ZERO compaction, every
  message there costing up to 19 times the price of a message in a fresh
  session (51k).

What this hook does:
  At the END of a response (Stop event, never in the middle of an action), it
  reads the context actually consumed from the transcript and shows a reminder
  when a threshold is crossed. It compacts nothing by itself, it blocks nothing,
  and it injects NO text into the context (the message is displayed on screen,
  not added to the conversation): its token cost is therefore zero.

User rule: compact at the end of a topic, never in the middle. The hook
therefore only signals; it is the user who judges whether the topic is finished.

Defensive by construction: any anomaly (empty stdin, unreadable JSON, missing
transcript) ends with a silent exit 0. This hook must never prevent a response
from completing.
"""

import json
import os
import sys
import tempfile

# 60% of a 1M window. Adjustable without touching the code.
THRESHOLD = int(os.environ.get("CONTEXT_GUARD_THRESHOLD", "600000"))
STEP = 100_000  # remind again every 100k above the threshold


def current_context(transcript):
    """Last known context of the transcript, in tokens. 0 if unreadable."""
    try:
        size = os.path.getsize(transcript)
    except OSError:
        return 0
    # Only read the end of the file: a transcript can weigh tens of MB.
    start = max(0, size - 2_000_000)
    try:
        with open(transcript, "rb") as fh:
            fh.seek(start)
            lines = fh.read().decode("utf-8", "ignore").splitlines()
    except OSError:
        return 0

    for line in reversed(lines):
        if '"usage"' not in line:
            continue
        try:
            usage = (json.loads(line).get("message") or {}).get("usage")
        except (ValueError, AttributeError):
            continue
        if not isinstance(usage, dict):
            continue
        total = (
            (usage.get("cache_read_input_tokens") or 0)
            + (usage.get("cache_creation_input_tokens") or 0)
            + (usage.get("input_tokens") or 0)
        )
        if total:
            return total
    return 0


def already_reported(session_id, step):
    """True if this step has already been announced for this session."""
    if not session_id:
        return False
    marker = os.path.join(
        tempfile.gettempdir(), f"claude-ctx-guard-{session_id[:16]}"
    )
    try:
        with open(marker) as fh:
            if int(fh.read().strip() or 0) >= step:
                return True
    except (OSError, ValueError):
        pass
    try:
        with open(marker, "w") as fh:
            fh.write(str(step))
    except OSError:
        pass
    return False


def main():
    try:
        payload = json.load(sys.stdin)
    except (ValueError, OSError):
        return

    transcript = payload.get("transcript_path")
    if not transcript or not os.path.exists(transcript):
        return

    context = current_context(transcript)
    if context < THRESHOLD:
        return

    step = (context // STEP) * STEP
    if already_reported(payload.get("session_id", ""), step):
        return

    pct = context * 100 // 1_000_000
    cost = max(1, context // 51_000)
    message = (
        f"⚠️  Context at {context // 1000}k ({pct}%). "
        f"Every message here costs about {cost}x that of a fresh session. "
        f"If your topic is finished: /compact, or open a fresh session."
    )

    # stderr is shown in the terminal; systemMessage is shown in the UI.
    # Neither enters the conversation's context.
    print(message, file=sys.stderr)
    print(json.dumps({"systemMessage": message}))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # a guardrail must never break a session
        pass
    sys.exit(0)
