"""Conflict-repair event mining.

Detects interpersonal conflict windows based on signal density, then
extracts per-event features (initiator, peak, first apology, resolution).
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from chatrel.lexicons import conflict as lex
from chatrel.schema import Chat
from chatrel.utils import chat_to_df, count_any, has_any

WINDOW_MIN = 45
MERGE_GAP_MIN = 45
MIN_EVENT_SCORE = 20
MIN_NEG_HITS = 4
MIN_NEG_DOMINANT_RATIO = 0.35
REQUIRE_STRONG_MARKER = True
MIN_EVENT_SPAN_SEC = 60


def _likely_interpersonal(text: str) -> bool:
    has_you = has_any(text, lex.SECOND_PERSON)
    mentions_third = has_any(text, lex.THIRD_PARTY_INDICATORS)
    return has_you or not mentions_third


def _score_all(df: pd.DataFrame) -> pd.DataFrame:
    for sig_name, phrases in lex.SIGNAL_SETS.items():
        df[f"s_{sig_name}"] = df["text"].apply(lambda t: count_any(t, phrases))
    df["msg_score"] = 0.0
    for sig_name, w in lex.SIGNAL_WEIGHTS.items():
        df["msg_score"] += df[f"s_{sig_name}"] * w
    df["interpersonal"] = df["text"].apply(_likely_interpersonal)
    return df


def _detect_events(df: pd.DataFrame) -> list[dict]:
    events = []
    n = len(df)
    i = 0
    while i < n:
        row = df.iloc[i]
        neg_sum = sum(row[f"s_{k}"] for k in lex.NEGATIVE_SIGNALS)
        if neg_sum == 0 or not row["interpersonal"]:
            i += 1
            continue
        start = i
        end = i
        last_ts = row["ts"]
        while end + 1 < n:
            next_ts = df.iloc[end + 1]["ts"]
            if next_ts - last_ts > WINDOW_MIN * 60:
                break
            end += 1
            last_ts = next_ts
        seg = df.iloc[start:end + 1]
        total_score = seg["msg_score"].sum()
        neg_total = sum(seg[f"s_{k}"].sum() for k in lex.NEGATIVE_SIGNALS)
        pos_total = sum(seg[f"s_{k}"].sum() for k in lex.POSITIVE_SIGNALS)
        neg_ratio = neg_total / max(neg_total + pos_total, 1)
        roles_with_neg = set()
        for _, r in seg.iterrows():
            for k in lex.NEGATIVE_SIGNALS:
                if r.get(f"s_{k}", 0) > 0:
                    roles_with_neg.add(r["role"])
                    break
        span_sec = int(seg["ts"].max() - seg["ts"].min())
        strong_hits = (seg["s_blame"].sum() + seg["s_threat"].sum()
                       + seg["s_stonewall"].sum())
        strong_ok = (not REQUIRE_STRONG_MARKER) or strong_hits > 0

        if (total_score >= MIN_EVENT_SCORE
            and neg_total >= MIN_NEG_HITS
            and neg_ratio >= MIN_NEG_DOMINANT_RATIO
            and strong_ok
            and len(roles_with_neg) >= 2
            and span_sec >= MIN_EVENT_SPAN_SEC):
            peak_idx = seg["msg_score"].idxmax()
            peak_row = df.loc[peak_idx]

            ap_rows = seg[seg["s_apology_strong"] > 0]
            first_apology = None
            if not ap_rows.empty:
                fa = ap_rows.iloc[0]
                first_apology = {
                    "role": fa["role"],
                    "ts": int(fa["ts"]),
                    "when": fa["dt"].strftime("%Y-%m-%d %H:%M"),
                    "text": fa["text"][:100],
                    "lag_min_from_start": round((fa["ts"] - seg["ts"].min()) / 60, 1),
                    "lag_min_from_peak": round((fa["ts"] - peak_row["ts"]) / 60, 1),
                }

            first_repair = None
            rep_rows = seg[seg["s_repair"] > 0]
            if not rep_rows.empty:
                fr = rep_rows.iloc[0]
                first_repair = {
                    "role": fr["role"], "ts": int(fr["ts"]),
                    "when": fr["dt"].strftime("%Y-%m-%d %H:%M"),
                    "text": fr["text"][:100],
                }

            initiator_row = None
            for _, r in seg.iterrows():
                if sum(r.get(f"s_{k}", 0) for k in lex.NEGATIVE_SIGNALS) > 0:
                    initiator_row = r
                    break

            post_end = seg["ts"].max()
            post_df = df[(df["ts"] > post_end) & (df["ts"] <= post_end + 30 * 60)]
            reconcile_found = (post_df["s_reconcile"].sum() > 0) or (post_df["s_repair"].sum() > 0)
            post2h = df[(df["ts"] > post_end) & (df["ts"] <= post_end + 2 * 3600)]
            post_pos = (post2h["s_reconcile"].sum() + post2h["s_repair"].sum()) if len(post2h) else 0

            samples = seg.nlargest(min(6, len(seg)), "msg_score")[
                ["dt", "role", "text", "msg_score"]
            ].to_dict("records")
            samples = [{
                "when": s["dt"].strftime("%Y-%m-%d %H:%M"),
                "role": s["role"], "text": s["text"][:180],
                "score": round(float(s["msg_score"]), 1),
            } for s in samples]
            samples.sort(key=lambda x: x["when"])

            events.append({
                "start_ts": int(seg["ts"].min()),
                "end_ts": int(seg["ts"].max()),
                "start": pd.to_datetime(seg["ts"].min(), unit="s").strftime("%Y-%m-%d %H:%M"),
                "end": pd.to_datetime(seg["ts"].max(), unit="s").strftime("%Y-%m-%d %H:%M"),
                "duration_min": round(span_sec / 60, 1),
                "n_msgs": int(len(seg)),
                "me_msgs": int((seg["role"] == "me").sum()),
                "partner_msgs": int((seg["role"] == "partner").sum()),
                "total_score": round(float(total_score), 1),
                "neg_hits": int(neg_total),
                "peak_when": peak_row["dt"].strftime("%Y-%m-%d %H:%M"),
                "peak_role": peak_row["role"],
                "peak_text": peak_row["text"][:200],
                "peak_score": round(float(peak_row["msg_score"]), 1),
                "initiator_role": initiator_row["role"] if initiator_row is not None else None,
                "initiator_text": initiator_row["text"][:150] if initiator_row is not None else None,
                "initiator_when": (initiator_row["dt"].strftime("%Y-%m-%d %H:%M")
                                    if initiator_row is not None else None),
                "first_apology": first_apology,
                "first_repair": first_repair,
                "reconcile_30m": bool(reconcile_found),
                "post_2h_msgs": int(len(post2h)),
                "post_2h_pos_signals": int(post_pos),
                "samples": samples,
            })
        i = end + 1
    return events


def _aggregate(events: list[dict]) -> dict:
    if not events:
        return {"n_events": 0}
    n = len(events)
    durations = [e["duration_min"] for e in events]
    initiators = Counter(e["initiator_role"] for e in events if e["initiator_role"])
    apologizers = Counter(e["first_apology"]["role"] for e in events if e["first_apology"])
    reconciled = sum(1 for e in events if e["reconcile_30m"])
    resolved_2h = sum(1 for e in events if e["post_2h_pos_signals"] > 0)
    apology_lags = [e["first_apology"]["lag_min_from_start"] for e in events if e["first_apology"]]
    apology_from_peak = [e["first_apology"]["lag_min_from_peak"] for e in events if e["first_apology"]]

    df_ev = pd.DataFrame([{
        "ts": e["start_ts"],
        "dt": datetime.fromtimestamp(e["start_ts"]),
        "duration": e["duration_min"],
        "score": e["total_score"],
    } for e in events])
    df_ev["month"] = df_ev["dt"].dt.to_period("M").astype(str)
    monthly = df_ev.groupby("month").agg(
        n=("ts", "count"),
        avg_dur=("duration", "mean"),
        total_score=("score", "sum"),
    ).reset_index()
    monthly["avg_dur"] = monthly["avg_dur"].round(1)
    monthly["total_score"] = monthly["total_score"].round(1)

    return {
        "n_events": n,
        "median_duration_min": round(float(np.median(durations)), 1),
        "mean_duration_min": round(float(np.mean(durations)), 1),
        "max_duration_min": round(float(max(durations)), 1),
        "initiator_counts": dict(initiators),
        "apologizer_counts": dict(apologizers),
        "reconciled_30m": reconciled,
        "reconciled_30m_pct": round(100 * reconciled / n, 1),
        "resolved_2h": resolved_2h,
        "resolved_2h_pct": round(100 * resolved_2h / n, 1),
        "median_apology_lag_min": (round(float(np.median(apology_lags)), 1) if apology_lags else None),
        "median_apology_from_peak_min": (round(float(np.median(apology_from_peak)), 1) if apology_from_peak else None),
        "events_with_apology": len(apology_lags),
        "events_without_apology": n - len(apology_lags),
        "monthly": monthly.to_dict("records"),
    }


def analyze_conflict(
    chat: Chat,
    *,
    output_dir: str | Path = ".",
    output_name: str = "conflict_events.json",
) -> dict:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = chat_to_df(chat)
    df = df[df["type"] == "text"].copy()
    df["text"] = df["text"].fillna("")
    df = df.sort_values("ts").reset_index(drop=True)
    df = _score_all(df)
    events = _detect_events(df)
    stats = _aggregate(events)

    result = {
        "display": chat.partner_name,
        "me_name": chat.me_name,
        "events": events,
        "stats": stats,
    }
    (output_dir / output_name).write_text(
        json.dumps(result, ensure_ascii=False, default=str), encoding="utf-8",
    )
    return result
