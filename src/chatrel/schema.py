"""Canonical chat schema for ChatRel.

Input format is a single JSON file::

    {
      "me_name": "Alex",          # display name of the "me" side
      "partner_name": "Sam",      # display name of the "partner" side
      "messages": [
        {"ts": 1700000000, "role": "me",      "text": "hi",      "type": "text"},
        {"ts": 1700000010, "role": "partner", "text": "hey!",    "type": "text"},
        ...
      ]
    }

``ts``   Unix timestamp in seconds (int or float).
``role`` One of ``"me"`` | ``"partner"``.
``text`` String. Empty allowed for non-text types.
``type`` Optional. One of ``"text"`` | ``"image"`` | ``"voice"`` | ``"sticker"`` |
         ``"video"`` | ``"voice_call"`` | ``"app_link_file"`` | ``"system"`` |
         ``"contact_card"``. Defaults to ``"text"``.

Messages MUST be sorted by ``ts`` ascending (loader enforces).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Iterable, Literal

Role = Literal["me", "partner"]
MsgType = Literal[
    "text", "image", "voice", "sticker", "video",
    "voice_call", "app_link_file", "system", "contact_card",
]

VALID_ROLES = {"me", "partner"}
VALID_TYPES = {
    "text", "image", "voice", "sticker", "video",
    "voice_call", "app_link_file", "system", "contact_card",
}


@dataclass
class Message:
    ts: float
    role: Role
    text: str = ""
    type: MsgType = "text"

    def validate(self) -> None:
        if self.role not in VALID_ROLES:
            raise ValueError(f"role must be one of {VALID_ROLES}, got {self.role!r}")
        if self.type not in VALID_TYPES:
            raise ValueError(f"type must be one of {VALID_TYPES}, got {self.type!r}")
        if not isinstance(self.ts, (int, float)):
            raise ValueError(f"ts must be number, got {type(self.ts).__name__}")


@dataclass
class Chat:
    me_name: str
    partner_name: str
    messages: list[Message] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.messages)

    def text_messages(self) -> list[Message]:
        return [m for m in self.messages if m.type == "text" and m.text]

    def to_dict(self) -> dict:
        return {
            "me_name": self.me_name,
            "partner_name": self.partner_name,
            "messages": [asdict(m) for m in self.messages],
        }


def load_chat(path: str | Path) -> Chat:
    """Load and validate a chat file."""
    path = Path(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"expected object at top level of {path}")
    me = data.get("me_name") or "Me"
    pa = data.get("partner_name") or "Partner"
    raw_msgs = data.get("messages") or []
    msgs: list[Message] = []
    for i, m in enumerate(raw_msgs):
        try:
            msg = Message(
                ts=float(m["ts"]),
                role=m["role"],
                text=m.get("text", "") or "",
                type=m.get("type", "text"),
            )
            msg.validate()
            msgs.append(msg)
        except (KeyError, ValueError) as e:
            raise ValueError(f"invalid message at index {i}: {e}") from e
    msgs.sort(key=lambda m: m.ts)
    return Chat(me_name=me, partner_name=pa, messages=msgs)


def save_chat(chat: Chat, path: str | Path) -> None:
    """Write chat to JSON."""
    Path(path).write_text(
        json.dumps(chat.to_dict(), ensure_ascii=False, indent=None),
        encoding="utf-8",
    )


def iter_text(chat: Chat) -> Iterable[Message]:
    """Iterate over non-empty text messages."""
    for m in chat.messages:
        if m.type == "text" and m.text:
            yield m
