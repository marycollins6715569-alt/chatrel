"""Telegram export adapter.

Telegram Desktop → Settings → Advanced → Export Telegram data → JSON.
The export produces ``result.json`` with per-chat message arrays.

Usage::

    from chatrel.adapters.telegram import convert
    chat = convert("result.json", partner_user_id=123456789)

``me`` is inferred from the ``from_id`` that is not ``partner_user_id``.
"""
from __future__ import annotations

import json
from pathlib import Path

from chatrel.schema import Chat, Message, save_chat


def convert(
    source: str | Path,
    *,
    partner_user_id: int | str | None = None,
    me_name: str = "Me",
    partner_name: str | None = None,
) -> Chat:
    """Convert a Telegram ``result.json`` to a Chat."""
    data = json.loads(Path(source).read_text(encoding="utf-8"))

    messages_src: list[dict] = []
    if "chats" in data and "list" in data["chats"]:
        # Full export with multiple chats: pick first personal chat if no hint
        for c in data["chats"]["list"]:
            if c.get("type") == "personal_chat":
                messages_src = c.get("messages", [])
                partner_name = partner_name or c.get("name")
                break
    elif "messages" in data:
        messages_src = data["messages"]
        partner_name = partner_name or data.get("name")

    if not messages_src:
        raise ValueError("no messages found in Telegram export")

    # Infer partner id from first non-me-like sender if not given
    if partner_user_id is None:
        for m in messages_src:
            fid = m.get("from_id") or m.get("from")
            if isinstance(fid, str) and fid.startswith("user"):
                partner_user_id = fid
                break

    msgs: list[Message] = []
    for m in messages_src:
        if m.get("type") != "message":
            continue
        fid = m.get("from_id") or m.get("from")
        role = "partner" if str(fid) == str(partner_user_id) else "me"
        text_parts = m.get("text", "")
        if isinstance(text_parts, list):
            text = "".join(p if isinstance(p, str) else p.get("text", "")
                             for p in text_parts)
        else:
            text = str(text_parts or "")
        from datetime import datetime
        ts = m.get("date_unixtime")
        if ts is None:
            date_str = m.get("date")
            if not date_str:
                continue
            ts = datetime.fromisoformat(date_str).timestamp()
        mtype = "text"
        if m.get("photo"):
            mtype = "image"
        elif m.get("file"):
            mtype = "app_link_file"
        elif m.get("voice_message"):
            mtype = "voice"
        msgs.append(Message(ts=float(ts), role=role, text=text, type=mtype))

    msgs.sort(key=lambda m: m.ts)
    return Chat(me_name=me_name, partner_name=partner_name or "Partner",
                 messages=msgs)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("--out", default="chat.json")
    ap.add_argument("--partner-id", default=None)
    ap.add_argument("--me-name", default="Me")
    ap.add_argument("--partner-name", default=None)
    args = ap.parse_args()
    chat = convert(args.source, partner_user_id=args.partner_id,
                    me_name=args.me_name, partner_name=args.partner_name)
    save_chat(chat, args.out)
    print(f"wrote {len(chat)} messages to {args.out}")
