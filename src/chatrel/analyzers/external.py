"""External-threat / resilience analyzer."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from chatrel.lexicons import external as lex
from chatrel.lexicons.conflict import NEGATIVE_SIGNALS as CONFLICT_NEG, SIGNAL_SETS as CONFLICT_SETS
from chatrel.schema import Chat
from chatrel.utils import chat_to_df, count_any, has_any

RESPONSE_WIN_MIN = 120


def _tag(df: pd.DataFrame) -> pd.DataFrame:
    for k, phrases in lex.ALL_DIMS.items():
        df[f"s_{k}"] = df["text"].apply(lambda t: count_any(t, phrases))
    df["threat_source"] = df[[f"s_{k}" for k in lex.THREAT_SOURCE]].sum(axis=1)
    df["internal_suspicion"] = df[[f"s_{k}" for k in lex.INTERNAL_SUSPICION]].sum(axis=1)
    df["defense_response"] = df[[f"s_{k}" for k in lex.DEFENSE_RESPONSE]].sum(axis=1)
    df["stressor_any"] = df[[f"s_{k}" for k in lex.STRESSORS]].sum(axis=1)
    for k, phrases in CONFLICT_SETS.items():
        if k not in ("apology_strong", "repair", "reconcile"):
            df[f"c_{k}"] = df["text"].apply(lambda t: count_any(t, phrases))
    return df


def _detect_events(df: pd.DataFrame) -> list[dict]:
    triggers = df[(df["threat_source"] > 0) | (df["internal_suspicion"] > 0)].copy()
    if triggers.empty:
        return []
    triggers = triggers.sort_values("ts").reset_index(drop=True)
    blocks = [[triggers.iloc[0]]]
    for i in range(1, len(triggers)):
        if triggers.iloc[i]["ts"] - blocks[-1][-1]["ts"] <= 60 * 60:
            blocks[-1].append(triggers.iloc[i])
        else:
            blocks.append([triggers.iloc[i]])

    out = []
    for block in blocks:
        bdf = pd.DataFrame(block)
        start_ts = int(bdf["ts"].min())
        end_ts = int(bdf["ts"].max())
        types = [k for k in (lex.THREAT_SOURCE + lex.INTERNAL_SUSPICION)
                 if bdf[f"s_{k}"].sum() > 0]
        first_trigger = bdf.iloc[0]
        trigger_role = first_trigger["role"]

        # Response
        response_df = df[(df["ts"] > end_ts) & (df["ts"] <= end_ts + RESPONSE_WIN_MIN * 60)]
        if len(response_df):
            other_role = "partner" if trigger_role == "me" else "me"
            other_resp = response_df[response_df["role"] == other_role]
            def s(col): return int(other_resp[col].sum()) if len(other_resp) else 0
            rp = {
                "total_msgs": int(len(other_resp)),
                "excl_strong": s("s_excl_strong"), "trust": s("s_trust"),
                "reassure": s("s_reassure"), "we_ness": s("s_we_ness"),
                "boundary": s("s_boundary"),
                "anger": s("c_anger"), "blame": s("c_blame"),
                "cry": s("c_cry"), "stonewall": s("c_stonewall"),
            }
            reassure_total = rp["excl_strong"] + rp["trust"] + rp["reassure"] + rp["we_ness"] + rp["boundary"]
            negative_total = rp["anger"] + rp["blame"] + rp["cry"] + rp["stonewall"]
            if reassure_total > negative_total and reassure_total >= 1:
                style = "secure"
            elif negative_total >= 2 and reassure_total == 0:
                style = "escalate"
            elif rp["total_msgs"] <= 2:
                style = "avoid"
            elif rp["total_msgs"] >= 3 and reassure_total == 0 and negative_total == 0:
                style = "divert"
            else:
                style = "mixed"
        else:
            rp = {"total_msgs": 0}
            style = "no_response"

        trig_samples = [{
            "when": row["dt"].strftime("%Y-%m-%d %H:%M"),
            "role": row["role"], "text": row["text"][:180],
            "types": [k for k in (lex.THREAT_SOURCE + lex.INTERNAL_SUSPICION)
                      if row.get(f"s_{k}", 0) > 0],
        } for _, row in bdf.iterrows()][:6]

        resp_samples = []
        if len(response_df):
            rs = response_df.copy()
            rs["resp_score"] = rs["defense_response"] + rs[[
                f"c_{k}" for k in CONFLICT_NEG if f"c_{k}" in rs.columns
            ]].sum(axis=1)
            top_resp = rs[rs["resp_score"] > 0].head(6)
            resp_samples = [{
                "when": r["dt"].strftime("%Y-%m-%d %H:%M"),
                "role": r["role"], "text": r["text"][:180],
            } for _, r in top_resp.iterrows()]

        out.append({
            "start_ts": start_ts, "end_ts": end_ts,
            "start": pd.to_datetime(start_ts, unit="s").strftime("%Y-%m-%d %H:%M"),
            "end": pd.to_datetime(end_ts, unit="s").strftime("%Y-%m-%d %H:%M"),
            "trigger_role": trigger_role,
            "trigger_types": types,
            "threat_count": int(bdf["threat_source"].sum()),
            "suspicion_count": int(bdf["internal_suspicion"].sum()),
            "trigger_samples": trig_samples,
            "response_profile": rp,
            "response_style": style,
            "response_samples": resp_samples,
        })
    return out


def _overall(df: pd.DataFrame, events: list[dict]) -> dict:
    n_total = len(df)
    def total(col, role=None):
        sub = df if role is None else df[df["role"] == role]
        return int(sub[col].sum())
    def per_k(col, role=None):
        sub = df if role is None else df[df["role"] == role]
        return round(float(sub[col].sum() / max(len(sub), 1) * 1000), 3)

    threat_exposure = {k: total(f"s_{k}") for k in lex.THREAT_SOURCE}
    threat_exposure["total"] = sum(threat_exposure.values())

    suspicion = {
        "me": {k: total(f"s_{k}", "me") for k in lex.INTERNAL_SUSPICION},
        "partner": {k: total(f"s_{k}", "partner") for k in lex.INTERNAL_SUSPICION},
    }
    suspicion["me_total"] = sum(suspicion["me"].values())
    suspicion["partner_total"] = sum(suspicion["partner"].values())

    defense = {
        "me": {k: per_k(f"s_{k}", "me") for k in lex.DEFENSE_RESPONSE},
        "partner": {k: per_k(f"s_{k}", "partner") for k in lex.DEFENSE_RESPONSE},
    }
    def dscore(role):
        raw = sum(defense[role].values())
        return round(float(min(100, np.log1p(raw) * 25)), 1)
    defense["me_score"] = dscore("me")
    defense["partner_score"] = dscore("partner")

    stressor_counts = {s: total(f"s_{s}") for s in lex.STRESSORS}

    style_counts = Counter(e["response_style"] for e in events)
    trigger_role_counts = Counter(e["trigger_role"] for e in events)

    df_m = df.copy()
    df_m["month"] = df_m["dt"].dt.to_period("M").astype(str)
    monthly = df_m.groupby("month").agg(
        threat=("threat_source", "sum"),
        suspicion=("internal_suspicion", "sum"),
        defense=("defense_response", "sum"),
        stressor=("stressor_any", "sum"),
    ).astype(int).reset_index().to_dict("records")

    n_events = len(events)
    secure_pct = 100 * style_counts.get("secure", 0) / n_events if n_events else 100
    low_susp = max(0.0, 100 - (suspicion["me_total"] + suspicion["partner_total"]) / max(n_total / 1000, 1))
    defense_avg = (defense["me_score"] + defense["partner_score"]) / 2
    threat_rate = threat_exposure["total"] / max(n_total / 1000, 1)
    defense_rate = sum(total(f"s_{k}") for k in lex.DEFENSE_RESPONSE) / max(n_total / 1000, 1)
    balance = min(100.0, defense_rate / max(threat_rate + defense_rate, 1) * 100)

    rci = round(
        0.35 * defense_avg
        + 0.25 * secure_pct
        + 0.20 * min(100, low_susp)
        + 0.20 * balance, 1,
    )

    return {
        "n_total_text": int(n_total),
        "n_me": int((df.role == "me").sum()),
        "n_partner": int((df.role == "partner").sum()),
        "threat_exposure": threat_exposure,
        "suspicion": suspicion,
        "defense": defense,
        "stressor_counts": stressor_counts,
        "style_counts": dict(style_counts),
        "trigger_role_counts": dict(trigger_role_counts),
        "monthly": monthly,
        "secure_resp_pct": round(secure_pct, 1),
        "low_suspicion_score": round(low_susp, 1),
        "defense_avg_score": round(defense_avg, 1),
        "balance_score": round(balance, 1),
        "rci": rci,
        "n_events": n_events,
    }


def analyze_external(
    chat: Chat,
    *,
    output_dir: str | Path = ".",
    output_name: str = "resilience_metrics.json",
) -> dict:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = chat_to_df(chat)
    df["text"] = df["text"].fillna("")
    df = df[df["type"] == "text"].copy().reset_index(drop=True)
    df = _tag(df)
    events = _detect_events(df)
    m = _overall(df, events)

    result = {
        "display": chat.partner_name,
        "me_name": chat.me_name,
        "metrics": m,
        "events": events,
    }
    (output_dir / output_name).write_text(
        json.dumps(result, ensure_ascii=False, default=str), encoding="utf-8",
    )
    return result
