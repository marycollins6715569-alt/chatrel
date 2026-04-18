"""Memory-book highlight miner — extracts high-value moments per chapter."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

from chatrel.lexicons import depth as lex
from chatrel.schema import Chat
from chatrel.utils import chat_to_df, count_any, has_any


def _laugh_score(t: str) -> int:
    if not t:
        return 0
    m = re.findall(r"哈{2,}|嘻{2,}|嘿{2,}|hhh+|233+", t)
    return max((len(s) for s in m), default=0)


def analyze_memory(
    chat: Chat,
    *,
    depth_metrics: dict | None = None,
    output_dir: str | Path = ".",
    output_name: str = "memory_book_data.json",
) -> dict:
    """Extract memory-book chapters from a chat."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = chat_to_df(chat)
    df["text"] = df["text"].fillna("")
    df_text = df[df["type"] == "text"].copy().reset_index(drop=True)
    first_day = df_text["dt"].min()
    last_day = df_text["dt"].max()

    LOVE_ALL = (lex.LOVE_EXPLICIT | lex.LONGING | lex.HEART_FLUTTER
                | lex.PHYSICAL_AFFECTION | lex.PET_NAMES_SEED)
    df_text["love_score"] = df_text["text"].apply(lambda t: count_any(t, LOVE_ALL))
    df_text["disclosure_deep_score"] = df_text["text"].apply(
        lambda t: count_any(t, lex.DISCLOSURE_DEEP))
    df_text["laugh"] = df_text["text"].apply(_laugh_score)
    NEG_MARK = {"滚", "气死", "分手", "操", "妈的", "傻逼", "闭嘴"}
    df_text["has_neg"] = df_text["text"].apply(lambda t: has_any(t, NEG_MARK))

    # Chapter 1: Meeting era (first 300 msgs)
    first_period = df_text.head(300)
    def safe_sample(pool, n, rs=1):
        if pool.empty: return pool
        return pool.sample(min(n, len(pool)), random_state=rs)
    meet_me = safe_sample(
        first_period[(first_period["role"] == "me") & (first_period["char_len"] >= 5)
                     & (first_period["char_len"] <= 120)], 12, 1)
    meet_p = safe_sample(
        first_period[(first_period["role"] == "partner") & (first_period["char_len"] >= 5)
                     & (first_period["char_len"] <= 120)], 12, 2)
    meet_all = pd.concat([meet_me, meet_p]).sort_values("ts")
    meet = [{
        "when": r["dt"].strftime("%Y-%m-%d %H:%M"),
        "role": r["role"], "text": r["text"][:300],
    } for _, r in meet_all.iterrows()]

    # Chapter 2: Firsts (from depth milestones if provided)
    firsts = []
    if depth_metrics and depth_metrics.get("milestones", {}).get("either"):
        for label, info in sorted(depth_metrics["milestones"]["either"].items(),
                                    key=lambda x: x[1]["day"]):
            firsts.append({
                "label": label,
                "day": info["day"],
                "when": info["when"],
                "role": info["role"],
                "text": info["text_preview"][:200],
            })

    # Chapter 3: Sweetest
    sweet_pool = df_text[(df_text["love_score"] >= 1) & (~df_text["has_neg"]) &
                           (df_text["char_len"] >= 4) & (df_text["char_len"] <= 300)].copy()
    sweet_pool["sweet_score"] = sweet_pool["love_score"] * 2 + (sweet_pool["char_len"] > 15).astype(int)
    sweet_top = sweet_pool.nlargest(60, "sweet_score")
    sweet = [{"when": r["dt"].strftime("%Y-%m-%d %H:%M"), "role": r["role"],
              "text": r["text"][:400], "score": int(r["sweet_score"])}
             for _, r in sweet_top.iterrows()]

    # Chapter 4: Declarations (long + love)
    declare_pool = df_text[(df_text["love_score"] >= 1) & (df_text["char_len"] >= 20)
                            & (df_text["char_len"] <= 500) & (~df_text["has_neg"])].copy()
    declare_pool["declare_sc"] = declare_pool["love_score"] * 3 + declare_pool["char_len"] / 20
    declare_top = declare_pool.nlargest(30, "declare_sc")
    declare = [{"when": r["dt"].strftime("%Y-%m-%d %H:%M"), "role": r["role"],
                "text": r["text"][:500], "score": round(float(r["declare_sc"]), 1)}
               for _, r in declare_top.iterrows()]

    # Chapter 5: Deep disclosures
    deep_pool = df_text[(df_text["disclosure_deep_score"] >= 1)
                         & (df_text["char_len"] >= 10) & (df_text["char_len"] <= 500)].copy()
    deep_pool["deep_sc"] = deep_pool["disclosure_deep_score"] * 2 + deep_pool["char_len"] / 30
    deep_top = deep_pool.nlargest(40, "deep_sc")
    deep = [{"when": r["dt"].strftime("%Y-%m-%d %H:%M"), "role": r["role"],
             "text": r["text"][:500], "score": round(float(r["deep_sc"]), 1)}
            for _, r in deep_top.iterrows()]

    # Chapter 6: Laughter
    laugh_pool = df_text[df_text["laugh"] >= 3]
    laugh_top = laugh_pool.nlargest(30, "laugh")
    laugh = [{"when": r["dt"].strftime("%Y-%m-%d %H:%M"), "role": r["role"],
              "text": r["text"][:300], "score": int(r["laugh"])}
             for _, r in laugh_top.iterrows()]

    # Chapter 7: Private lexicon (from depth)
    private = depth_metrics.get("private_lexicon", []) if depth_metrics else []
    private_chapter = []
    for w in private[:80]:
        if isinstance(w, dict):
            private_chapter.append(w)
        else:  # tuple or list
            private_chapter.append({
                "word": w[0], "count": w[1], "baseline": w[2], "ratio": w[3],
            })

    # Chapter 8: Top days by message volume
    daily = df_text.groupby("date").size().sort_values(ascending=False).head(10)
    top_days = []
    for d, cnt in daily.items():
        day_df = df_text[df_text["date"] == d]
        hl = day_df.nlargest(3, "love_score")
        top_days.append({
            "date": str(d),
            "day_from_start": (d - first_day.date()).days,
            "msg_count": int(cnt),
            "love_count": int(day_df["love_score"].sum()),
            "highlights": [{"role": r["role"], "text": r["text"][:200],
                            "when": r["dt"].strftime("%H:%M")}
                           for _, r in hl.iterrows()],
        })

    # Chapter 9-10: Role-specific best
    def top_by_role(role, k=15):
        sub = df_text[(df_text["role"] == role) & (~df_text["has_neg"]) & (df_text["char_len"] >= 5)].copy()
        sub["sc"] = sub["love_score"] * 2 + sub["disclosure_deep_score"] * 2 + sub["char_len"] / 40
        top = sub.nlargest(k, "sc")
        return [{"when": r["dt"].strftime("%Y-%m-%d %H:%M"), "text": r["text"][:400],
                 "score": round(float(r["sc"]), 1)} for _, r in top.iterrows()]

    # Search index
    search_df = df_text[
        (df_text["love_score"] >= 1) |
        (df_text["disclosure_deep_score"] >= 1) |
        (df_text["laugh"] >= 3) |
        (df_text["char_len"] >= 50)
    ].copy()
    if len(search_df) > 5000:
        search_df = search_df.nlargest(5000, "char_len")
    search_data = [{
        "t": r["dt"].strftime("%Y-%m-%d %H:%M"),
        "r": "me" if r["role"] == "me" else "ta",
        "x": r["text"][:300],
    } for _, r in search_df.iterrows()]

    result = {
        "display": chat.partner_name,
        "me_name": chat.me_name,
        "first_day": first_day.strftime("%Y-%m-%d"),
        "last_day": last_day.strftime("%Y-%m-%d"),
        "span_days": int((last_day - first_day).days + 1),
        "total_text": int(len(df_text)),
        "chapters": {
            "meet": meet,
            "firsts": firsts,
            "sweet": sweet,
            "declare": declare,
            "deep": deep,
            "laugh": laugh,
            "private_lexicon": private_chapter,
            "top_days": top_days,
            "ta_best": top_by_role("partner"),
            "me_best": top_by_role("me"),
        },
        "search_data": search_data,
    }
    (output_dir / output_name).write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8",
    )
    return result
