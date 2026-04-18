"""Conflict-repair report renderer."""
from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio

from chatrel.renderers.common import html_page


def _fig_monthly(stats: dict) -> str:
    m = stats.get("monthly", [])
    months = [x["month"] for x in m]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=months, y=[x["n"] for x in m], name="Events", marker_color="#d9534f"))
    fig.add_trace(go.Scatter(x=months, y=[x["avg_dur"] for x in m], name="Avg duration (min)",
                              yaxis="y2", line=dict(color="#333", width=2.5)))
    fig.update_layout(
        title="Conflict monthly trend (count + avg duration)",
        height=300, template="plotly_white", hovermode="x unified",
        yaxis=dict(title="events"),
        yaxis2=dict(title="minutes", overlaying="y", side="right"),
    )
    return pio.to_html(fig, include_plotlyjs=False, full_html=False)


def _fig_duration(events: list[dict]) -> str:
    durs = [e["duration_min"] for e in events]
    fig = go.Figure(data=[go.Histogram(x=durs, nbinsx=25, marker_color="#d9534f")])
    fig.update_layout(title="Duration distribution (min)", height=260, template="plotly_white")
    return pio.to_html(fig, include_plotlyjs=False, full_html=False)


def render_conflict_report(result: dict, output_path: str | Path,
                             *, me_name: str = "Me", partner_name: str = "Partner") -> Path:
    output_path = Path(output_path)
    events = result["events"]
    stats = result["stats"]

    if not events:
        body = "<p class='muted'>No conflict events detected in this dataset.</p>"
    else:
        fig_m = _fig_monthly(stats)
        fig_d = _fig_duration(events)

        # Event cards (top 10 by score)
        evs_sorted = sorted(events, key=lambda e: -e["total_score"])[:10]

        def card(e):
            ap = ""
            if e.get("first_apology"):
                fa = e["first_apology"]
                ap = (f"<div class='card' style='padding:8px;background:#f0f9f0'>"
                      f"🩹 First apology by <b>{fa['role']}</b> "
                      f"({fa['lag_min_from_peak']} min after peak): {fa['text']}"
                      f"</div>")
            sample_rows = "".join(
                f"<tr><td>{s['when']}</td><td><b>{s['role']}</b></td><td>{s['text']}</td></tr>"
                for s in e["samples"]
            )
            return f"""
            <div class="card" style="border-left:3px solid #d9534f">
              <h3>{e['start']} → {e['end'].split(' ')[1]} · {e['duration_min']} min · {e['n_msgs']} msgs · score {e['total_score']}</h3>
              <p><b>Initiator</b> ({e['initiator_role']}): {e['initiator_text']}</p>
              <p><b>Peak</b> ({e['peak_role']}): {e['peak_text']}</p>
              {ap}
              <details><summary>Samples ({len(e['samples'])})</summary>
                <table class="tbl">{sample_rows}</table>
              </details>
            </div>
            """

        cards = "".join(card(e) for e in evs_sorted)

        kpis = f"""
        <div class="kpi-grid">
          <div class="kpi"><div class="lbl">Events</div><div class="v">{stats['n_events']}</div></div>
          <div class="kpi"><div class="lbl">Median dur</div><div class="v">{stats['median_duration_min']} <span class="muted">min</span></div></div>
          <div class="kpi"><div class="lbl">Me init</div><div class="v">{stats['initiator_counts'].get('me',0)}</div></div>
          <div class="kpi"><div class="lbl">Partner init</div><div class="v">{stats['initiator_counts'].get('partner',0)}</div></div>
          <div class="kpi"><div class="lbl">Me apology</div><div class="v">{stats['apologizer_counts'].get('me',0)}</div></div>
          <div class="kpi"><div class="lbl">Partner apology</div><div class="v">{stats['apologizer_counts'].get('partner',0)}</div></div>
          <div class="kpi"><div class="lbl">Median apol lag</div><div class="v">{stats.get('median_apology_lag_min','—')} <span class="muted">min</span></div></div>
          <div class="kpi"><div class="lbl">2h recovery</div><div class="v">{stats['resolved_2h_pct']}%</div></div>
        </div>
        """

        body = f"""
        {kpis}
        <div class="grid2">
          <div class="card">{fig_m}</div>
          <div class="card">{fig_d}</div>
        </div>
        <h2>Top events (by intensity)</h2>
        {cards}
        <div class="method">
          Events require signal density ≥ 20, ≥ 4 negative hits, negative/(pos+neg) ≥ 0.35,
          at least one strong marker (blame/threat/stonewall), and both roles appearing.
          Based on Gottman repair-attempt dynamics.
        </div>
        """

    header_bg = "linear-gradient(135deg,#d9534f 0%,#f0ad4e 100%)"
    html = html_page(
        f"Conflict-Repair Report · {me_name} × {partner_name}",
        header_bg,
        f"{result['stats'].get('n_events', 0)} events",
        body,
    )
    output_path.write_text(html, encoding="utf-8")
    return output_path
