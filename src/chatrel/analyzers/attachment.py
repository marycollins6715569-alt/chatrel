"""Attachment (ECR-R style) scoring + Gottman ratio + 12-week forecast + EWS."""
from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from chatrel.lexicons import attachment as lex
from chatrel.lexicons.conflict import (
    NEGATIVE_SIGNALS as CONFLICT_NEG, SIGNAL_SETS as CONFLICT_SETS,
)
from chatrel.schema import Chat
from chatrel.utils import chat_to_df, count_any, has_any


# ========== Attachment ==========
def _attachment_scores(df_text: pd.DataFrame) -> dict:
    out = {}
    for role in ("me", "partner"):
        sub = df_text[df_text["role"] == role]
        n = len(sub)
        if n == 0:
            continue
        r = {}
        for k, phrases in lex.ATTACH_DIMS.items():
            hits = sub["text"].apply(lambda t: count_any(t, phrases)).sum()
            r[k] = round(float(hits / n * 1000), 3)
            r[f"{k}_msg_pct"] = round(
                100 * sub["text"].apply(lambda t: has_any(t, phrases)).sum() / n, 3
            )

        def composite(groups):
            raw = sum(r[g] for g in groups)
            return round(float(min(100, np.log1p(raw) * 18)), 1)
        r["anxiety_score"] = composite(lex.ANXIETY_GROUPS)
        r["avoidance_score"] = composite(lex.AVOIDANCE_GROUPS)
        r["security_score"] = composite(lex.SECURITY_GROUPS)
        r["horsemen_total_per_1000"] = round(float(sum(r[g] for g in lex.HORSEMEN)), 3)

        short_ratio = (sub["char_len"] <= 2).sum() / n
        r["short_reply_ratio"] = round(float(short_ratio * 100), 2)
        r["avg_len"] = round(float(sub["char_len"].mean()), 2)
        r["median_len"] = int(sub["char_len"].median())
        out[role] = r
    return out


def _behavioral(df_all: pd.DataFrame) -> dict:
    df_sorted = df_all.sort_values("ts").reset_index(drop=True)
    results = {"me": {}, "partner": {}}

    burst_me = burst_partner = 0
    streak_me = streak_partner = 0
    for _, r in df_sorted.iterrows():
        role = r["role"]
        if role not in ("me", "partner"):
            continue
        if role == "me":
            streak_me += 1
            if streak_partner >= 3:
                burst_partner += 1
            streak_partner = 0
        else:
            streak_partner += 1
            if streak_me >= 3:
                burst_me += 1
            streak_me = 0
    if streak_me >= 3:
        burst_me += 1
    if streak_partner >= 3:
        burst_partner += 1
    results["me"]["burst_count"] = burst_me
    results["partner"]["burst_count"] = burst_partner

    resp_me, resp_partner = [], []
    prev_role, prev_ts = None, None
    for _, r in df_sorted.iterrows():
        role, ts = r["role"], r["ts"]
        if role not in ("me", "partner"):
            continue
        if prev_role and prev_role != role:
            gap = ts - prev_ts
            if gap <= 24 * 3600:
                (resp_me if role == "me" else resp_partner).append(gap)
        prev_role, prev_ts = role, ts

    def rstats(a):
        if not a:
            return {}
        arr = np.array(a)
        return {
            "n": len(arr),
            "median_s": int(np.median(arr)),
            "mean_s": int(np.mean(arr)),
            "p90_s": int(np.percentile(arr, 90)),
            "very_fast_pct": float((arr <= 30).mean() * 100),
            "slow_pct": float((arr > 3600).mean() * 100),
        }
    results["me"]["response"] = rstats(resp_me)
    results["partner"]["response"] = rstats(resp_partner)
    return results


def _classify(scores: dict) -> dict:
    anx_vals = [scores[r]["anxiety_score"] for r in scores]
    avo_vals = [scores[r]["avoidance_score"] for r in scores]
    anx_th = float(np.median(anx_vals))
    avo_th = float(np.median(avo_vals))
    out = {}
    for role, s in scores.items():
        a, v = s["anxiety_score"], s["avoidance_score"]
        if a >= anx_th and v >= avo_th:
            style = "fearful"
        elif a >= anx_th:
            style = "anxious"
        elif v >= avo_th:
            style = "avoidant"
        else:
            style = "secure"
        out[role] = {
            "style": style,
            "style_label": lex.STYLE_LABELS[style],
            "style_label_zh": lex.STYLE_LABELS_ZH[style],
            "anxiety_score": a, "avoidance_score": v,
            "security_score": s["security_score"],
        }
    return out


COUPLE_DYNAMICS_EN = {
    "secure-secure": ("Optimal Pair",
        "Both secure: high trust, flexible conflict handling, best long-term stability."),
    "secure-anxious": ("Stable Anchor",
        "Secure partner provides steady availability, can gradually reduce anxious partner's separation distress."),
    "anxious-secure": ("Stable Anchor",
        "Secure partner provides steady availability, can gradually reduce anxious partner's separation distress."),
    "secure-avoidant": ("Gradual Tuning",
        "Secure partner can accommodate avoidant independence. Key: don't push intimacy; avoidant learns to depend."),
    "avoidant-secure": ("Gradual Tuning",
        "Secure partner can accommodate avoidant independence. Key: don't push intimacy; avoidant learns to depend."),
    "anxious-avoidant": ("Anxious-Avoidant Trap",
        "Classic high-conflict pair: anxious pursues → avoidant withdraws → anxious pursues harder... fastest satisfaction decline if uninterrupted."),
    "avoidant-anxious": ("Anxious-Avoidant Trap",
        "Classic high-conflict pair: anxious pursues → avoidant withdraws → anxious pursues harder..."),
    "anxious-anxious": ("Resonance",
        "Both sensitive to separation. Strong short-term bond but mutual panic when either becomes unavailable."),
    "avoidant-avoidant": ("Parallel",
        "Both prefer independence. Low conflict but shallow — may drift toward roommate mode."),
    "fearful-fearful": ("Double Fear",
        "Both want closeness but fear hurt — oscillating distance, high emotional volatility."),
    "fearful-secure": ("Healing Potential",
        "Secure partner is best healing environment for fearful type — requires staying and consistently proving safety."),
    "secure-fearful": ("Healing Potential",
        "Secure partner is best healing environment for fearful type."),
    "fearful-avoidant": ("Hot-cold Mismatch",
        "Fearful approaches and retreats; avoidant keeps distance. High instability unless both commit to slower pace."),
    "avoidant-fearful": ("Hot-cold Mismatch",
        "Fearful approaches and retreats; avoidant keeps distance. High instability unless both commit to slower pace."),
    "fearful-anxious": ("High Volatility",
        "Both fear rejection but express it differently — anxious pursues, fearful oscillates. Frequent escalation cycles."),
    "anxious-fearful": ("High Volatility",
        "Both fear rejection but express it differently — anxious pursues, fearful oscillates."),
}


def _dynamic(cls: dict) -> dict:
    me_style = cls["me"]["style"]
    pa_style = cls["partner"]["style"]
    key = f"{me_style}-{pa_style}"
    label, narr = COUPLE_DYNAMICS_EN.get(key, ("Uncategorized", "Not in the common-pairs table."))
    return {"pair_key": key, "label": label, "narrative": narr}


# ========== Forecast ==========
def _forecast(y: list[float], n_future: int = 12, lookback: int = 8) -> dict:
    y = np.array(y, dtype=float)
    if len(y) < lookback:
        lookback = max(3, len(y) // 2)
    recent = y[-lookback:]
    x_r = np.arange(len(recent))
    slope, intercept = np.polyfit(x_r, recent, 1)
    latest = float(y[-1])
    long_mean = float(y.mean())
    recent_std = float(recent.std())

    damping = 0.7
    base, opt, pess = [], [], []
    cur_b, cur_o, cur_p = latest, latest, latest
    low_floor = max(0.0, long_mean - float(y.std()))
    for i in range(1, n_future + 1):
        step_b = slope * (damping ** i)
        cur_b = cur_b + step_b + 0.08 * (long_mean - cur_b)
        cur_b = max(0.0, min(100.0, cur_b))
        base.append(round(cur_b, 1))

        step_o = max(slope, 0.0) * (damping ** i)
        cur_o = cur_o + step_o + 0.15 * (max(long_mean, latest) - cur_o) + 0.2 * max(0.0, 0.3 * recent_std)
        cur_o = max(0.0, min(100.0, cur_o))
        opt.append(round(cur_o, 1))

        step_p = min(slope, 0.0) * 1.3
        cur_p = cur_p + step_p + 0.10 * (low_floor - cur_p)
        cur_p = max(0.0, min(100.0, cur_p))
        pess.append(round(cur_p, 1))

    trend_label = (
        "rising" if slope > 0.5 else
        "mild-rise" if slope > 0.1 else
        "stable" if abs(slope) <= 0.1 else
        "mild-decline" if slope > -0.5 else
        "declining"
    )
    return {
        "base": base, "optimistic": opt, "pessimistic": pess,
        "slope_per_week": round(float(slope), 3),
        "trend_label": trend_label,
        "latest": round(latest, 1),
        "long_mean": round(long_mean, 1),
        "long_std": round(float(y.std()), 1),
        "recent_std": round(recent_std, 1),
        "lookback_weeks": lookback,
    }


# ========== Gottman ==========
def _gottman(df_text: pd.DataFrame) -> dict:
    df = df_text.copy()
    df["week"] = df["dt"].dt.to_period("W-SUN").astype(str)
    df["pos_hits"] = df["text"].apply(lambda t: count_any(t, lex.POS_AFFECT))
    df["neg_hits"] = df["text"].apply(lambda t: count_any(t, lex.NEG_AFFECT))
    wk = df.groupby("week")[["pos_hits", "neg_hits"]].sum()
    wk["ratio"] = wk["pos_hits"] / np.maximum(wk["neg_hits"], 1)
    wk["ratio_clip"] = wk["ratio"].clip(0, 20)
    return {
        "weeks": wk.index.tolist(),
        "pos": wk["pos_hits"].astype(int).tolist(),
        "neg": wk["neg_hits"].astype(int).tolist(),
        "ratio": wk["ratio"].round(2).tolist(),
        "ratio_clip": wk["ratio_clip"].round(2).tolist(),
        "overall_ratio": round(float(wk["pos_hits"].sum() / max(wk["neg_hits"].sum(), 1)), 2),
    }


def _horsemen_trend(df_text: pd.DataFrame) -> dict:
    df = df_text.copy()
    df["week"] = df["dt"].dt.to_period("W-SUN").astype(str)
    out = {"weeks": sorted(df["week"].unique())}
    for h in lex.HORSEMEN:
        hits = df.groupby("week").apply(
            lambda g: g["text"].apply(lambda t: count_any(t, lex.ATTACH_DIMS[h])).sum(),
            include_groups=False,
        )
        out[h] = hits.reindex(out["weeks"], fill_value=0).tolist()
    return out


# ========== EWS ==========
def _ews(ids_series: list[float], weeks: list[str]) -> dict:
    s = pd.Series(ids_series)
    rolling_var = s.rolling(6, min_periods=2).var().round(2).tolist()
    rolling_mean = s.rolling(6, min_periods=2).mean().round(2).tolist()
    rolling_ar1 = []
    for i in range(len(ids_series)):
        start = max(0, i - 5)
        seg = s.iloc[start:i + 1]
        if len(seg) < 3:
            rolling_ar1.append(None)
        else:
            ac = seg.autocorr(lag=1)
            rolling_ar1.append(round(ac, 3) if pd.notna(ac) else None)
    var_arr = pd.Series(rolling_var).dropna()
    ar1_arr = pd.Series([x for x in rolling_ar1 if x is not None])
    var_slope = (np.polyfit(np.arange(min(8, len(var_arr))), var_arr.tail(8).values, 1)[0]
                  if len(var_arr) >= 3 else 0.0)
    ar1_slope = (np.polyfit(np.arange(min(8, len(ar1_arr))), ar1_arr.tail(8).values, 1)[0]
                  if len(ar1_arr) >= 3 else 0.0)

    return {
        "series": {
            "weeks": weeks,
            "rolling_var_w6": rolling_var,
            "rolling_mean_w6": rolling_mean,
            "rolling_ar1_w6": rolling_ar1,
        },
        "summary": {
            "var_trend": round(float(var_slope), 3),
            "ar1_trend": round(float(ar1_slope), 3),
            "rising_variance": var_slope > 2.0,
            "rising_ar1": ar1_slope > 0.02,
            "warning": (var_slope > 2.0) and (ar1_slope > 0.02),
        },
    }


# ========== Main ==========
def analyze_attachment_forecast(
    chat: Chat,
    *,
    depth_metrics: dict | None = None,
    output_dir: str | Path = ".",
    output_name: str = "attachment_forecast.json",
) -> dict:
    """Run attachment classification + Gottman + forecast + EWS.

    Args:
        depth_metrics: Pre-computed depth metrics dict (from analyze_depth).
            If not provided, must be re-computed externally; forecasts need
            the IDS/Sternberg time series.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = chat_to_df(chat)
    df["text"] = df["text"].fillna("")
    df_text = df[df["type"] == "text"].copy()
    if df_text.empty:
        raise ValueError("no text messages in chat")

    scores = _attachment_scores(df_text)
    behav = _behavioral(df)
    for role in ("me", "partner"):
        scores[role].update(behav.get(role, {}))
    cls = _classify(scores)
    dyn = _dynamic(cls)

    if depth_metrics is None:
        raise ValueError("depth_metrics required — run analyze_depth first")

    fc = {}
    for key in ("ids", "intimacy", "passion", "commitment", "ritual"):
        fc[key] = _forecast(depth_metrics["depth_ts"][key])

    ids_series = depth_metrics["depth_ts"]["ids"]
    weeks_past = depth_metrics["depth_ts"]["weeks"]
    ews = _ews(ids_series, weeks_past)
    gottman = _gottman(df_text)
    horsemen = _horsemen_trend(df_text)

    # Future weeks
    last_week = weeks_past[-1] if weeks_past else None
    future_dates = []
    if last_week:
        last_end = last_week.split("/")[-1]
        try:
            last_date = datetime.strptime(last_end, "%Y-%m-%d")
            future_dates = [(last_date + timedelta(weeks=i)).strftime("%Y-%m-%d")
                             for i in range(1, 13)]
        except Exception:
            future_dates = [f"week+{i}" for i in range(1, 13)]

    # Milestone ETA
    latest_ids = ids_series[-1]
    peak = max(ids_series)

    def find_cross(arr, th, direction):
        for i, v in enumerate(arr):
            if direction == "up" and v >= th: return i + 1
            if direction == "down" and v <= th: return i + 1
        return None

    eta = {
        "peak_recovery_base": find_cross(fc["ids"]["base"], peak * 0.95, "up"),
        "peak_recovery_opt": find_cross(fc["ids"]["optimistic"], peak * 0.95, "up"),
        "drop_below_50_base": find_cross(fc["ids"]["base"], 50, "down"),
        "drop_below_50_pess": find_cross(fc["ids"]["pessimistic"], 50, "down"),
        "drop_below_30_pess": find_cross(fc["ids"]["pessimistic"], 30, "down"),
    }

    output = {
        "display": chat.partner_name,
        "me_name": chat.me_name,
        "target": chat.partner_name,
        "attachment": {"scores": scores, "classification": cls, "couple_dynamic": dyn},
        "forecast": fc,
        "future_weeks": future_dates,
        "ews": ews,
        "gottman": {"pn": gottman, "horsemen": horsemen},
        "milestone_eta": eta,
    }
    (output_dir / output_name).write_text(
        json.dumps(output, ensure_ascii=False, default=str), encoding="utf-8",
    )
    return output
