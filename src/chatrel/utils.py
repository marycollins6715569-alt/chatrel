"""Utility helpers shared across analyzers."""
from __future__ import annotations

from typing import Iterable

import pandas as pd

from chatrel.schema import Chat


def chat_to_df(chat: Chat) -> pd.DataFrame:
    """Convert a Chat to a pandas DataFrame with dt/date/hour/dow columns."""
    rows = [
        {"ts": m.ts, "role": m.role, "text": m.text, "type": m.type}
        for m in chat.messages
    ]
    df = pd.DataFrame(rows)
    if df.empty:
        df["dt"] = pd.to_datetime([])
        return df
    df["dt"] = pd.to_datetime(df["ts"], unit="s")
    df["date"] = df["dt"].dt.date
    df["hour"] = df["dt"].dt.hour
    df["dow"] = df["dt"].dt.dayofweek
    df["char_len"] = df["text"].fillna("").str.len().astype(int)
    return df


def has_any(text: str | None, phrases: Iterable[str]) -> bool:
    if not text:
        return False
    return any(p in text for p in phrases)


def count_any(text: str | None, phrases: Iterable[str]) -> int:
    if not text:
        return 0
    return sum(text.count(p) for p in phrases)


def me_name(chat: Chat) -> str:
    return chat.me_name or "Me"


def partner_name(chat: Chat) -> str:
    return chat.partner_name or "Partner"
