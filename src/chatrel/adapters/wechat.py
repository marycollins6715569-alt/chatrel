"""WeChat adapter — **documentation only**.

This module does not bundle any WeChat decryption logic. It points you to
external tools that produce a chat export ChatRel can consume.

-------------------------------------------------------------------------
Why no bundled decryption?
-------------------------------------------------------------------------
WeChat's local database is encrypted with SQLCipher 4. Decryption requires
reading the running WeChat process's memory for the session key — this is
a legally ambiguous area and tooling has been subject to DMCA takedowns
(July 2025). ChatRel keeps that concern out of the project entirely.

-------------------------------------------------------------------------
Workflow (summary)
-------------------------------------------------------------------------
1. Install one of these third-party tools (your own responsibility):

   * **WeChat 4.x (Weixin.exe)** — https://github.com/ylytdeng/wechat-decrypt
   * **WeChat 3.x (WeChat.exe)** — https://github.com/xaoyaoo/PyWxDump
   * **WeChatMsg / MemoTrace GUI** — https://github.com/LC044/WeChatMsg

2. Follow that tool's instructions to:
   (a) extract the decryption key from the running WeChat process
   (b) decrypt the ``Msg_*.db`` SQLite databases
   (c) export the conversation with a specific contact

3. Convert the export to ChatRel's canonical schema. The helper below does
   this for the common case where you have decrypted SQLite files.

-------------------------------------------------------------------------
Minimal example (Weixin 4.x post-decrypt)
-------------------------------------------------------------------------
After running ``python main.py decrypt`` from ``wechat-decrypt``, you will
have ``decrypted/message/message_0.db`` etc. Call
:func:`from_weixin4_sqlite` with your own wxid and the partner's wxid.
"""
from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path

from chatrel.schema import Chat, Message

TYPE_NAMES = {
    1: "text", 3: "image", 34: "voice", 42: "contact_card", 43: "video",
    47: "sticker", 48: "location", 49: "app_link_file", 50: "voice_call",
    10000: "system",
}


def _md5(s: str) -> str:
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def from_weixin4_sqlite(
    decrypted_dir: str | Path,
    *,
    me_wxid: str,
    partner_wxid: str,
    partner_name: str,
    me_name: str = "Me",
) -> Chat:
    """Load a conversation from *decrypted* Weixin 4.x Msg_*.db files.

    Expects the ``decrypted_dir`` layout produced by
    ``ylytdeng/wechat-decrypt``::

        decrypted_dir/
          message/
            message_0.db
            message_1.db
            ...

    Args:
        decrypted_dir: The root ``decrypted/`` folder.
        me_wxid: Your own WeChat ID (starts with ``wxid_`` or similar).
        partner_wxid: Partner's WeChat ID.
        partner_name: Display name for the partner.
        me_name: Display name for you.

    Returns:
        A :class:`chatrel.schema.Chat` with messages from all found DBs.
    """
    decrypted_dir = Path(decrypted_dir)
    h = _md5(partner_wxid)
    rows: list[Message] = []

    msg_dbs = sorted((decrypted_dir / "message").glob("message_*.db"))
    if not msg_dbs:
        raise FileNotFoundError(
            f"no message_*.db files under {decrypted_dir/'message'}")

    for db_path in msg_dbs:
        conn = sqlite3.connect(db_path)
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT name FROM sqlite_master WHERE name=?", (f"Msg_{h}",)
            )
            if cur.fetchone() is None:
                continue

            cur.execute("SELECT rowid, user_name FROM Name2Id")
            id2name = {int(rid): u for rid, u in cur.fetchall()}

            cur.execute(
                f"SELECT local_id, local_type, real_sender_id, create_time, "
                f"message_content FROM Msg_{h} ORDER BY create_time, local_id"
            )
            for _, mtype, sid, ts, content in cur.fetchall():
                user = id2name.get(sid, "")
                if user == me_wxid:
                    role = "me"
                elif user == partner_wxid:
                    role = "partner"
                else:
                    continue  # system/other
                base_type = mtype & 0xFF if mtype > 10000 else mtype
                tname = TYPE_NAMES.get(mtype, TYPE_NAMES.get(base_type, "text"))
                if mtype not in TYPE_NAMES and tname == "text":
                    tname = "text"
                text = content if mtype == 1 and isinstance(content, str) else ""
                rows.append(Message(
                    ts=float(ts), role=role, text=text or "",
                    type=tname if tname in {
                        "text", "image", "voice", "sticker", "video",
                        "voice_call", "app_link_file", "system", "contact_card",
                    } else "text",
                ))
        finally:
            conn.close()

    rows.sort(key=lambda m: m.ts)
    return Chat(me_name=me_name, partner_name=partner_name, messages=rows)


if __name__ == "__main__":
    import argparse
    from chatrel.schema import save_chat

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("decrypted_dir", help="Path to the 'decrypted' directory.")
    ap.add_argument("--me-wxid", required=True)
    ap.add_argument("--partner-wxid", required=True)
    ap.add_argument("--partner-name", required=True)
    ap.add_argument("--me-name", default="Me")
    ap.add_argument("--out", default="chat.json")
    args = ap.parse_args()

    chat = from_weixin4_sqlite(
        args.decrypted_dir,
        me_wxid=args.me_wxid, partner_wxid=args.partner_wxid,
        partner_name=args.partner_name, me_name=args.me_name,
    )
    save_chat(chat, args.out)
    print(f"wrote {len(chat)} messages to {args.out}")
