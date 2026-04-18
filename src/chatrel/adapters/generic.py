"""Generic CSV / plain-JSON adapter.

Reads a CSV or JSON file with columns/keys ``ts, role, text`` (and
optional ``type``). Use when no dedicated adapter exists.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from chatrel.schema import Chat, Message, save_chat


def convert_csv(
    source: str | Path,
    *,
    me_name: str = "Me",
    partner_name: str = "Partner",
    me_label: str = "me",
    partner_label: str = "partner",
) -> Chat:
    """Convert a CSV with ``ts,role,text[,type]`` columns."""
    msgs: list[Message] = []
    with open(source, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ts = float(row["ts"])
            role_raw = row["role"].strip()
            if role_raw == me_label:
                role = "me"
            elif role_raw == partner_label:
                role = "partner"
            else:
                role = role_raw  # must already be "me" or "partner"
            msgs.append(Message(
                ts=ts,
                role=role,
                text=row.get("text", "") or "",
                type=row.get("type") or "text",
            ))
    msgs.sort(key=lambda m: m.ts)
    return Chat(me_name=me_name, partner_name=partner_name, messages=msgs)


def convert_json(
    source: str | Path,
    *,
    me_name: str = "Me",
    partner_name: str = "Partner",
) -> Chat:
    """Convert a plain JSON list of messages ``[{ts, role, text, type?}, ...]``."""
    data = json.loads(Path(source).read_text(encoding="utf-8"))
    if isinstance(data, dict) and "messages" in data:
        data = data["messages"]
    if not isinstance(data, list):
        raise ValueError("expected list of message objects")
    msgs = [
        Message(
            ts=float(m["ts"]),
            role=m["role"],
            text=m.get("text", "") or "",
            type=m.get("type", "text"),
        ) for m in data
    ]
    msgs.sort(key=lambda m: m.ts)
    return Chat(me_name=me_name, partner_name=partner_name, messages=msgs)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("--out", default="chat.json")
    ap.add_argument("--format", choices=["csv", "json"], default=None,
                     help="Auto-detected from extension if omitted.")
    ap.add_argument("--me", default="Me")
    ap.add_argument("--partner", default="Partner")
    args = ap.parse_args()
    src = Path(args.source)
    fmt = args.format or src.suffix.lstrip(".").lower()
    if fmt == "csv":
        chat = convert_csv(src, me_name=args.me, partner_name=args.partner)
    else:
        chat = convert_json(src, me_name=args.me, partner_name=args.partner)
    save_chat(chat, args.out)
    print(f"wrote {len(chat)} messages to {args.out}")
