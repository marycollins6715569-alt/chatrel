"""Depth/intimacy-progression report renderer."""
from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio

from chatrel.renderers.common import html_page


def _fig_ids(dt: dict) -> str:
    w = dt["weeks"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=w, y=dt["intimacy"], name="Intimacy", stackgroup="one",
                              mode="none", fillcolor="rgba(79,140,255,0.35)"))
    fig.add_trace(go.Scatter(x=w, y=dt["passion"], name="Passion", stackgroup="one",
                              mode="none", fillcolor="rgba(255,90,126,0.30)"))
    fig.add_trace(go.Scatter(x=w, y=dt["commitment"], name="Commitment", stackgroup="one",
                              mode="none", fillcolor="rgba(125,95,255,0.28)"))
    fig.add_trace(go.Scatter(x=w, y=dt["ritual"], name="Ritual", stackgroup="one",
                              mode="none", fillcolor="rgba(255,190,70,0.28)"))
    fig.add_trace(go.Scatter(x=w, y=dt["ids"], name="IDS", mode="lines+markers",
                              line=dict(color="#111", width=3), marker=dict(size=5)))
    fig.update_layout(
        title="Intimacy Depth Score (weekly) · 0.35·Intimacy + 0.30·Passion + 0.20·Commitment + 0.15·Ritual",
        height=380, template="plotly_white", hovermode="x unified",
        margin=dict(l=40, r=20, t=60, b=40),
    )
    return pio.to_html(fig, include_plotlyjs=False, full_html=False)


def _fig_sternberg(s: dict) -> str:
    w = s["weeks"]
    def avg(a, b): return [(x + y) / 2 for x, y in zip(a, b)]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=w, y=avg(s["intimacy_me"], s["intimacy_p"]),
                              name="Intimacy", line=dict(color="#4f8cff", width=3)))
    fig.add_trace(go.Scatter(x=w, y=avg(s["passion_me"], s["passion_p"]),
                              name="Passion", line=dict(color="#ff5a7e", width=3)))
    fig.add_trace(go.Scatter(x=w, y=avg(s["commitment_me"], s["commitment_p"]),
                              name="Commitment", line=dict(color="#7d5fff", width=3)))
    fig.update_layout(
        title="Sternberg Triangular Components (weekly)",
        height=360, template="plotly_white", hovermode="x unified",
        yaxis=dict(range=[0, 100]),
    )
    return pio.to_html(fig, include_plotlyjs=False, full_html=False)


def _fig_ritual(r: dict) -> str:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=r["weeks"], y=[v * 100 for v in r["morning_ratio"]],
                              name="Morning greetings", line=dict(color="#ffb547")))
    fig.add_trace(go.Scatter(x=r["weeks"], y=[v * 100 for v in r["night_ratio"]],
                              name="Night greetings", line=dict(color="#7d5fff")))
    fig.add_trace(go.Scatter(x=r["weeks"], y=[v * 100 for v in r["checkin_ratio"]],
                              name="Check-ins", line=dict(color="#5cb85c")))
    fig.update_layout(
        title="Daily rituals intensity (% of days per week with that signal)",
        height=300, template="plotly_white", hovermode="x unified",
        yaxis=dict(range=[0, 100]),
    )
    return pio.to_html(fig, include_plotlyjs=False, full_html=False)


def render_depth_report(metrics: dict, output_path: str | Path, *, me_name: str = "Me",
                         partner_name: str = "Partner") -> Path:
    output_path = Path(output_path)
    v = metrics
    fig_ids = _fig_ids(v["depth_ts"])
    fig_st = _fig_sternberg(v["sternberg"])
    fig_r = _fig_ritual(v["ritual"])

    phases_rows = "".join(
        f"<tr><td><b>{p['stage']}</b></td><td>{p['date_start']}</td><td>{p['date_end']}</td>"
        f"<td>day {p['day_start']}–{p['day_end']}</td></tr>"
        for p in v["phases"]
    )

    # Milestones
    miles = v.get("milestones", {}).get("either", {})
    miles_rows = "".join(
        f"<tr><td>{m.get('day', '—')}</td><td>{m.get('when', '')}</td>"
        f"<td>{name}</td><td>{m.get('role', '')}</td>"
        f"<td>{m.get('text_preview', '')}</td></tr>"
        for name, m in sorted(miles.items(), key=lambda x: x[1].get("day", 0))
    )

    # KPIs
    ids_latest = v["depth_ts"]["ids"][-1] if v["depth_ts"]["ids"] else 0
    ids_peak = max(v["depth_ts"]["ids"]) if v["depth_ts"]["ids"] else 0
    kpis = f"""
    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">Total text</div><div class="v">{v['total_text_msgs']:,}</div></div>
      <div class="kpi"><div class="lbl">Span (days)</div><div class="v">{v['span_days']}</div></div>
      <div class="kpi"><div class="lbl">IDS latest</div><div class="v">{ids_latest}</div></div>
      <div class="kpi"><div class="lbl">IDS peak</div><div class="v">{ids_peak}</div></div>
      <div class="kpi"><div class="lbl">Intimacy</div><div class="v" style="color:#4f8cff">{v['depth_ts']['intimacy'][-1]}</div></div>
      <div class="kpi"><div class="lbl">Passion</div><div class="v" style="color:#ff5a7e">{v['depth_ts']['passion'][-1]}</div></div>
      <div class="kpi"><div class="lbl">Commitment</div><div class="v" style="color:#7d5fff">{v['depth_ts']['commitment'][-1]}</div></div>
      <div class="kpi"><div class="lbl">Max streak</div><div class="v">{v['streaks']['max_streak']}</div></div>
      <div class="kpi"><div class="lbl">Coverage</div><div class="v">{v['streaks']['coverage_pct']}%</div></div>
    </div>
    """

    body = f"""
    <h2>Overview</h2>
    <div class="muted">{v['first_day']} → {v['last_day']} · {v['span_days']} days · {v['total_text_msgs']:,} text messages</div>
    {kpis}

    <h2>Knapp Stages</h2>
    <div class="card">
      <table class="tbl"><thead>
        <tr><th>Stage</th><th>Start</th><th>End</th><th>Days</th></tr>
      </thead><tbody>{phases_rows}</tbody></table>
    </div>

    <h2>Composite Intimacy Depth Score</h2>
    <div class="card">{fig_ids}</div>

    <h2>Sternberg Triangular Components</h2>
    <div class="card">{fig_st}</div>

    <h2>Daily Rituals</h2>
    <div class="card">{fig_r}</div>

    <h2>Milestones</h2>
    <div class="card">
      <table class="tbl"><thead>
        <tr><th>Day</th><th>When</th><th>Event</th><th>Role</th><th>Preview</th></tr>
      </thead><tbody>{miles_rows}</tbody></table>
    </div>

    <div class="method">
      <b>Methodology</b>: Sternberg (1986) triangular theory · Knapp (1978) relational
      stages · Altman &amp; Taylor (1973) social penetration · Pennebaker LIWC.
      All scores are proxy signals derived from lexicon matches, not validated scales.
      See <code>docs/methodology.md</code>.
    </div>
    """
    header_bg = "linear-gradient(135deg,#4f8cff 0%,#7d5fff 55%,#ff5a7e 100%)"
    html = html_page(
        f"Depth Report · {me_name} × {partner_name}",
        header_bg,
        f"{v['first_day']} → {v['last_day']} · {v['total_text_msgs']:,} messages",
        body,
    )
    output_path.write_text(html, encoding="utf-8")
    return output_path
