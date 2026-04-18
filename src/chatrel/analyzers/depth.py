"""Depth / intimacy-progression analyzer (Sternberg + Knapp + Altman-Taylor).

Computes weekly signal series, Sternberg triad scores, Knapp phase
anchors, a composite Intimacy Depth Score (IDS), relationship
milestones, and a private-lexicon word list.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from chatrel.lexicons import depth as lex
from chatrel.schema import Chat
from chatrel.utils import chat_to_df, count_any, has_any


def _substring_count(text: str, phrases: set[str]) -> int:
    return count_any(text, phrases)


def _signal_series_by_role(df_wk, phrases, role, all_weeks):
    sub = df_wk[df_wk["role"] == role]
    hits = sub["text"].apply(lambda t: 1 if has_any(t, phrases) else 0)
    out = hits.groupby(sub["week"]).sum()
    return out.reindex(all_weeks, fill_value=0).tolist()


def _signal_count_by_role(df_wk, phrases, role, all_weeks):
    sub = df_wk[df_wk["role"] == role]
    cnt = sub["text"].apply(lambda t: _substring_count(t, phrases))
    out = cnt.groupby(sub["week"]).sum()
    return out.reindex(all_weeks, fill_value=0).tolist()


def analyze_depth(
    chat: Chat,
    *,
    baseline_chats: list[Chat] | None = None,
    output_dir: str | Path = ".",
    output_name: str = "depth_metrics.json",
) -> dict:
    """Run the depth analyzer and write the metrics JSON.

    Args:
        chat: The chat to analyze.
        baseline_chats: Optional other chats (with different partners) used to
            detect "private lexicon" — words common here but not elsewhere.
        output_dir: Where to write the JSON.
        output_name: File name.

    Returns:
        The metrics dict (also written to disk).
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = chat_to_df(chat)
    df = df[df["type"] == "text"].copy()
    if df.empty:
        raise ValueError("no text messages in chat")
    df["text"] = df["text"].fillna("")
    first_day = df["dt"].min()
    last_day = df["dt"].max()
    span_days = (last_day - first_day).days

    df["week"] = df["dt"].dt.to_period("W-SUN").astype(str)
    all_weeks = sorted(df["week"].unique())

    # Weekly raw signals
    weekly: dict = {"week": all_weeks}
    for name, phrases in lex.ALL_DIMS.items():
        weekly[f"{name}_me_n"] = _signal_series_by_role(df, phrases, "me", all_weeks)
        weekly[f"{name}_p_n"] = _signal_series_by_role(df, phrases, "partner", all_weeks)
        weekly[f"{name}_me_c"] = _signal_count_by_role(df, phrases, "me", all_weeks)
        weekly[f"{name}_p_c"] = _signal_count_by_role(df, phrases, "partner", all_weeks)
    WE = {"我们", "咱", "咱们", "俩", "我俩"}
    weekly["we_me"] = _signal_count_by_role(df, WE, "me", all_weeks)
    weekly["we_p"] = _signal_count_by_role(df, WE, "partner", all_weeks)

    wk_total_me = df[df.role == "me"].groupby("week").size().reindex(all_weeks, fill_value=0)
    wk_total_p = df[df.role == "partner"].groupby("week").size().reindex(all_weeks, fill_value=0)
    weekly["msgs_me"] = wk_total_me.astype(int).tolist()
    weekly["msgs_p"] = wk_total_p.astype(int).tolist()
    weekly["msgs_total"] = (wk_total_me + wk_total_p).astype(int).tolist()

    # Sternberg 0-100 per week per role
    def sternberg_score(dim: str, role: str) -> list[float]:
        total_msgs = np.array(weekly[f"msgs_{'me' if role=='me' else 'p'}"])
        subs = lex.STERNBERG[dim]
        hits = np.zeros(len(all_weeks))
        for s in subs:
            col = f"{s}_{'me' if role=='me' else 'p'}_n"
            hits += np.array(weekly[col])
        per_k = hits / np.maximum(total_msgs, 1) * 1000
        sq = np.log1p(per_k)
        mx = sq.max() if sq.max() > 0 else 1
        return (sq / mx * 100).round(1).tolist()

    s_scores = {
        "weeks": all_weeks,
        "intimacy_me": sternberg_score("intimacy", "me"),
        "intimacy_p": sternberg_score("intimacy", "partner"),
        "passion_me": sternberg_score("passion", "me"),
        "passion_p": sternberg_score("passion", "partner"),
        "commitment_me": sternberg_score("commitment", "me"),
        "commitment_p": sternberg_score("commitment", "partner"),
    }

    # Ritual
    df["has_morning"] = df["text"].apply(lambda t: has_any(t, lex.MORNING_GREETING))
    df["has_night"] = df["text"].apply(lambda t: has_any(t, lex.NIGHT_GREETING))
    df["has_checkin"] = df["text"].apply(lambda t: has_any(t, lex.CHECK_IN))

    def _ratio(col: str) -> list[float]:
        ser = df.groupby("week").apply(
            lambda x: x.loc[x[col], "date"].nunique(), include_groups=False
        )
        return (ser.reindex(all_weeks, fill_value=0).astype(float) / 7).tolist()
    ritual = {
        "weeks": all_weeks,
        "morning_ratio": _ratio("has_morning"),
        "night_ratio": _ratio("has_night"),
        "checkin_ratio": _ratio("has_checkin"),
    }

    # Milestones: first occurrence of key phrase sets
    milestones: dict = {}
    queries = [
        ("first_love_you", {"爱你", "我爱你"}),
        ("first_miss_you", {"想你", "好想你"}),
        ("first_together", {"在一起", "谈恋爱"}),
        ("first_bf_gf", {"女朋友", "男朋友", "对象", "女友", "男友"}),
        ("first_husband_wife", {"老婆", "老公"}),
        ("first_baby", {"宝宝", "宝贝", "宝"}),
        ("first_kiss_hug", {"亲亲", "抱抱", "亲一个", "mua", "么么"}),
        ("first_we_future", {"我们以后", "等我们", "以后一起", "以后我们"}),
        ("first_forever", {"一辈子", "永远", "到老", "一生"}),
        ("first_marriage", {"结婚", "嫁", "娶", "婚礼"}),
        ("first_morning", {"早安", "早上好"}),
        ("first_night", {"晚安", "做个好梦"}),
        ("first_dream_of_you", {"梦到你", "梦见你"}),
        ("first_apology", {"对不起", "我错了", "抱歉"}),
        ("first_fight", {"吵架", "生气了"}),
        ("first_heartache", {"心疼你", "心疼", "疼你"}),
        ("first_only_you", {"只爱你", "只有你", "只喜欢你"}),
    ]
    for role_key, role_val in [("me", "me"), ("partner", "partner"), ("either", None)]:
        milestones[role_key] = {}
        for name, phrases in queries:
            sub = df if role_val is None else df[df.role == role_val]
            for _, row in sub.iterrows():
                if has_any(row["text"], phrases):
                    milestones[role_key][name] = {
                        "ts": int(row["ts"]),
                        "when": row["dt"].strftime("%Y-%m-%d %H:%M"),
                        "day": (row["dt"].date() - first_day.date()).days,
                        "role": row["role"],
                        "text_preview": row["text"][:120],
                    }
                    break

    # Private lexicon: common here, rare in baseline_chats
    target_tokens: Counter[str] = Counter()
    for t in df["text"]:
        for m in re.findall(r"[\u4e00-\u9fa5]{2,4}", t):
            target_tokens[m] += 1
    baseline_tokens: Counter[str] = Counter()
    for bc in (baseline_chats or []):
        for msg in bc.messages:
            if msg.type != "text" or not msg.text:
                continue
            for m in re.findall(r"[\u4e00-\u9fa5]{2,4}", msg.text):
                baseline_tokens[m] += 1
    private: list[tuple[str, int, int, float]] = []
    target_total = sum(target_tokens.values()) or 1
    baseline_total = sum(baseline_tokens.values()) or 1
    scale = target_total / baseline_total
    for w, c in target_tokens.items():
        if c < 10:
            continue
        b_scaled = baseline_tokens.get(w, 0) * scale
        if b_scaled < c / 10:
            private.append((w, c, baseline_tokens.get(w, 0),
                            round(c / max(b_scaled, 0.5), 2)))
    private.sort(key=lambda x: -x[1])
    private_top = private[:80]

    # IDS composite
    def combine(me, p): return (np.array(me) + np.array(p)) / 2
    intimacy_c = combine(s_scores["intimacy_me"], s_scores["intimacy_p"])
    passion_c = combine(s_scores["passion_me"], s_scores["passion_p"])
    commit_c = combine(s_scores["commitment_me"], s_scores["commitment_p"])
    ritual_c = (
        (np.array(ritual["morning_ratio"]) + np.array(ritual["night_ratio"])
         + np.array(ritual["checkin_ratio"])) / 3 * 100
    ).clip(0, 100)

    def smooth(a, w=3):
        return pd.Series(a).rolling(w, min_periods=1, center=True).mean().round(1).tolist()
    intimacy_s = smooth(intimacy_c)
    passion_s = smooth(passion_c)
    commit_s = smooth(commit_c)
    ritual_s = smooth(ritual_c)
    ids = (
        0.35 * np.array(intimacy_s)
        + 0.30 * np.array(passion_s)
        + 0.20 * np.array(commit_s)
        + 0.15 * np.array(ritual_s)
    ).round(1).tolist()

    depth_ts = {
        "weeks": all_weeks,
        "intimacy": intimacy_s,
        "passion": passion_s,
        "commitment": commit_s,
        "ritual": ritual_s,
        "ids": ids,
    }

    # Knapp phases
    e = milestones["either"]
    def day(k): return e.get(k, {}).get("day")
    _greets = [d for d in [day("first_morning"), day("first_night")] if d is not None]
    p_greet = min(_greets) if _greets else None
    anchors = [
        ("greet", p_greet, "Experimenting"),
        ("love", day("first_love_you"), "Intensifying"),
        ("we_future", day("first_we_future"), "Integrating"),
        ("marriage", day("first_marriage") or day("first_forever"), "Bonding"),
    ]
    seen: set[int] = set()
    sorted_anchors = []
    for _, dv, stage in sorted(anchors, key=lambda x: (x[1] if x[1] is not None else 99999)):
        if dv is None or dv in seen:
            continue
        seen.add(dv)
        sorted_anchors.append((stage, dv))
    phases = [("Initiating", 0)] + sorted_anchors
    phase_list = []
    for i, (stage, start) in enumerate(phases):
        end = phases[i + 1][1] if i + 1 < len(phases) else span_days
        phase_list.append({
            "stage": stage,
            "day_start": int(start), "day_end": int(end),
            "date_start": (first_day + pd.Timedelta(days=int(start))).strftime("%Y-%m-%d"),
            "date_end": (first_day + pd.Timedelta(days=int(end))).strftime("%Y-%m-%d"),
        })

    # Streaks
    days_with = set(df["date"])
    cur = first_day.date()
    streaks = []
    curst = 0
    while cur <= last_day.date():
        if cur in days_with:
            curst += 1
        else:
            if curst > 0:
                streaks.append(curst)
            curst = 0
        cur = cur + pd.Timedelta(days=1)
    if curst > 0:
        streaks.append(curst)
    streak_stats = {
        "max_streak": int(max(streaks)) if streaks else 0,
        "avg_streak": round(float(np.mean(streaks)), 1) if streaks else 0,
        "days_with_msg": len(days_with),
        "coverage_pct": round(100 * len(days_with) / max(span_days + 1, 1), 1),
    }

    # Recent 30-day snapshot
    cutoff = last_day - pd.Timedelta(days=30)
    recent = df[df["dt"] >= cutoff]
    def pct(phrases):
        if recent.empty: return 0.0
        return round(100 * recent["text"].apply(lambda t: has_any(t, phrases)).sum() / len(recent), 2)
    recent_snap = {
        "days": 30,
        "total_msgs": int(len(recent)),
        "me": int((recent.role == "me").sum()),
        "partner": int((recent.role == "partner").sum()),
        "love_pct": pct(lex.LOVE_EXPLICIT | lex.LONGING),
        "deep_disclosure_pct": pct(lex.DISCLOSURE_DEEP),
        "future_together_pct": pct(lex.FUTURE_TOGETHER),
    }

    result = {
        "display": chat.partner_name,
        "me_name": chat.me_name,
        "first_day": first_day.strftime("%Y-%m-%d"),
        "last_day": last_day.strftime("%Y-%m-%d"),
        "span_days": int(span_days),
        "total_text_msgs": int(len(df)),
        "weekly_raw": weekly,
        "sternberg": s_scores,
        "ritual": ritual,
        "depth_ts": depth_ts,
        "milestones": milestones,
        "private_lexicon": private_top,
        "phases": phase_list,
        "recent_snap": recent_snap,
        "streaks": streak_stats,
    }

    out_path = output_dir / output_name
    out_path.write_text(json.dumps(result, ensure_ascii=False, default=str), encoding="utf-8")
    return result
