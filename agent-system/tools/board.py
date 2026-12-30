#!/usr/bin/env python3
"""How sessions share work without talking over each other: a queue of needs, and one writer per zone.

  board.py ask --from S --to S --need "..." --proof "..."    proof = command, query, file:line, or "unverified"
  board.py list                                              open needs
  board.py take ID --session S                               for LEASE_H hours, then it reopens by itself
  board.py done ID --session S --proof "..."                 only the session that took it
  board.py reserve ZONE --session S                          exit 3 = held by someone else; same lease, so run it
                                                             again to renew. "app" and "app/auth" are the same zone
  board.py release ZONE --session S
"""
import argparse
import datetime as dt
import sys

import store

LEASE_H = 2


def alive(lease):
    return bool(lease) and store.parse(lease["until"]) > store.now()


def overlap(one, other):
    one, other = one.strip("/") + "/", other.strip("/") + "/"
    return one.startswith(other) or other.startswith(one)


def load():
    needs, zones = {}, {}
    for event in store.events("board"):
        kind = event["kind"]
        if kind == "ask":
            needs[event["id"]] = {**event, "lease": None, "done": None}
        elif kind == "take":
            needs[event["id"]]["lease"] = event
        elif kind == "done":
            needs[event["id"]]["done"] = event
        elif kind == "reserve":
            zones[event["zone"]] = event
        elif kind == "release":
            zones.pop(event["zone"], None)
    return needs, zones


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="action", required=True)
    ask = sub.add_parser("ask")
    ask.add_argument("--from", dest="sender", required=True)
    for name in ("to", "need", "proof"):
        ask.add_argument(f"--{name}", required=True)
    sub.add_parser("list")
    for action in ("take", "done"):
        command = sub.add_parser(action)
        command.add_argument("id", type=int)
        command.add_argument("--session", required=True)
        if action == "done":
            command.add_argument("--proof", required=True)
    for action in ("reserve", "release"):
        command = sub.add_parser(action)
        command.add_argument("zone")
        command.add_argument("--session", required=True)
    args = parser.parse_args(argv)
    until = (store.now() + dt.timedelta(hours=LEASE_H)).isoformat()

    with store.locked("board"):
        needs, zones = load()
        if args.action == "list":
            for need in needs.values():
                if not need["done"]:
                    holder = f"taken by {need['lease']['session']}" if alive(need["lease"]) else "open"
                    print(f"{need['id']}. [{holder}] {need['sender']} -> {need['to']}: {need['need']} "
                          f"(proof: {need['proof']})")
            return 0
        if args.action == "ask":
            number = max(needs, default=0) + 1
            store.append("board", {"kind": "ask", "id": number, "sender": args.sender, "to": args.to,
                                   "need": args.need, "proof": args.proof})
            print(f"need {number} open")
            return 0
        if args.action in ("take", "done"):
            need = needs.get(args.id)
            if not need or need["done"]:
                print("unknown or already done")
                return 2
            mine = alive(need["lease"]) and need["lease"]["session"] == args.session
            if args.action == "take" and alive(need["lease"]) and not mine:
                print(f"held by {need['lease']['session']} until {need['lease']['until']}")
                return 3
            if args.action == "done" and not mine:
                print("take it first (your lease may have expired)")
                return 3
            event = {"until": until} if args.action == "take" else {"proof": args.proof}
            store.append("board", {"kind": args.action, "id": args.id, "session": args.session, **event})
            print(f"need {args.id} {'taken until ' + until if args.action == 'take' else 'done'}")
            return 0
        holder = next((z for name, z in zones.items() if overlap(name, args.zone) and alive(z)
                       and z["session"] != args.session), None)
        if holder:
            print(f"held by {holder['session']} until {holder['until']}")
            return 3
        if args.action == "release":
            held = [name for name in zones if (name.strip("/") + "/").startswith(args.zone.strip("/") + "/")]
            for name in held:
                store.append("board", {"kind": "release", "zone": name, "session": args.session})
            print(f"released: {held or 'nothing'}")
            return 0
        store.append("board", {"kind": "reserve", "zone": args.zone, "session": args.session, "until": until})
        print(f"{args.zone} reserved until {until}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
