#!/usr/bin/env python3
"""Earned autonomy: a kind of question stops being asked once your recommendations have been right long enough.

  decisions.py check KIND                                        exit 0 = decide alone, 3 = ask the human
  decisions.py answered KIND --recommended A --chosen B          after the human answered a question
  decisions.py decided KIND --choice A                           BEFORE acting alone; exit 3 = ask after all
  decisions.py judge ID good|wrong                               the human (or a hard fact) judges it later
  decisions.py report                                            what is open, what is still asked

Opens after STREAK answers in a row that match the recommendation. Closes, and starts again from zero, when more than
MAX_WRONG of the last WINDOW judged decisions were wrong, or as soon as the human answers something else.

Only the kinds that the human wrote in <home>/allowed-kinds.txt (one per line) can ever open: any other word is refused.
A kind that names a subject of NEVER is refused even from that file.
"""
import argparse
import re
import sys

import store

STREAK = 20
WINDOW = 20
MAX_WRONG = 2
MAX_UNJUDGED = 20
NEVER = ("money", "pay", "price", "refund", "budget", "access", "permission", "secret", "password", "token", "person",
         "people", "delet", "messag", "legal", "sensitive", "argent", "paie", "prix", "rembours", "acces", "accès",
         "droit", "personne", "suppr", "jurid", "sensible")


def forbidden(kind):
    """Beginnings of words, so 'secrets' and 'client messages' are refused like 'secret' and 'message'."""
    return any(word.startswith(NEVER) for word in re.split(r"[\W_]+", kind.lower()))


def allowed_kinds():
    path = store.HOME / "allowed-kinds.txt"
    return {line.strip() for line in path.read_text(encoding="utf-8").split("\n")} - {""} if path.exists() else set()


def state(kind):
    """Replay the journal. Returns (open, streak, wrong, unjudged)."""
    is_open, streak, verdicts, pending = False, 0, [], set()
    for event in store.events("decisions"):
        if event["kind_of"] != kind:
            continue
        if event["kind"] == "answered":
            streak = streak + 1 if event["recommended"] == event["chosen"] else 0
            is_open = is_open and streak > 0
            if streak >= STREAK and not is_open:
                is_open, verdicts = True, []
        elif event["kind"] == "decided":
            pending.add(event["id"])
        elif event["kind"] == "judge":
            pending.discard(event["id"])
            verdicts = (verdicts + [event["verdict"]])[-WINDOW:]
            if verdicts.count("wrong") > MAX_WRONG:
                is_open, streak, verdicts = False, 0, []
    return is_open, streak, verdicts.count("wrong"), len(pending)


def allowed(kind):
    is_open, _, _, unjudged = state(kind)
    return is_open and unjudged < MAX_UNJUDGED and kind in allowed_kinds() and not forbidden(kind)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("check").add_argument("kind")
    answered = sub.add_parser("answered")
    answered.add_argument("kind")
    answered.add_argument("--recommended", required=True)
    answered.add_argument("--chosen", required=True)
    decided = sub.add_parser("decided")
    decided.add_argument("kind")
    decided.add_argument("--choice", required=True)
    judge = sub.add_parser("judge")
    judge.add_argument("id", type=int)
    judge.add_argument("verdict", choices=("good", "wrong"))
    sub.add_parser("report")
    args = parser.parse_args(argv)

    with store.locked("decisions"):
        if args.action == "check":
            ok = allowed(args.kind)
            reason = "" if args.kind in allowed_kinds() else " (kind not listed in allowed-kinds.txt)"
            print("decide alone: run 'decided' first, then act" if ok else f"ask the human{reason}")
            return 0 if ok else 3
        if args.action == "answered":
            store.append("decisions", {"kind": "answered", "kind_of": args.kind,
                                       "recommended": args.recommended, "chosen": args.chosen})
            print(f"{args.kind}: streak {state(args.kind)[1]}/{STREAK}")
            return 0
        past = store.events("decisions")
        if args.action == "decided":
            if not allowed(args.kind):
                print("REFUSED: this kind goes to the human")
                return 3
            number = 1 + sum(e["kind"] == "decided" for e in past)
            store.append("decisions", {"kind": "decided", "kind_of": args.kind, "id": number, "choice": args.choice})
            print(f"decision {number} recorded")
            return 0
        if args.action == "judge":
            kind = next((e["kind_of"] for e in past if e["kind"] == "decided" and e["id"] == args.id), None)
            if kind is None or any(e["kind"] == "judge" and e["id"] == args.id for e in past):
                print("unknown or already judged")
                return 2
            store.append("decisions", {"kind": "judge", "kind_of": kind, "id": args.id, "verdict": args.verdict})
            print(f"{kind}: {'open' if allowed(kind) else 'asks the human'}")
            return 0
        for kind in sorted({e["kind_of"] for e in past}):
            _, streak, wrong, unjudged = state(kind)
            print(f"{kind}: {'OPEN' if allowed(kind) else 'asked'}, streak {streak}/{STREAK}, "
                  f"wrong {wrong}/{MAX_WRONG} allowed, waiting for a verdict {unjudged}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
