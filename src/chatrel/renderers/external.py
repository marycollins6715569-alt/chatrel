"""External resilience report renderer."""
from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio

from chatrel.renderers.common import html_page

THREAT_LABELS = {
    "ex_partner": "Ex-partner mentions",
    "suitor": "Suitor references",
    "other_interaction": "Other-gender interaction",
    "rival_direct": "Rival (homewrecker etc.)",
}

DEFENSE_LABELS = {
    "excl_strong": "Exclusivity (only you)",
    "trust": "Trust ('I trust you')",
    "reassure": "Reassurance (don't worry)",
    "we_ness": "We-ness (just us)",
    "boundary": "Boundary defense",
}


def _fig_threat(te: dict) -> str:
    labels = [THREAT_LABELS.get(k, k) for k in te if k != "total"]
    vals = [te[k] for k in te if k != "total"]
    fig = go.Figure(data=[go.Bar(x=labels, y=vals, marker_color="#d9534f",
                                   text=vals, textposition="outside")])
    fig.update_layout(title="Threat exposure (cumulative)", height=300, template="plotly_white")
    return pio.to_html(fig, include_plotlyjs=False, full_html=False)


def _fig_defense(defense: dict) -> str:
    labels = [DEFENSE_LABELS[k] for k in DEFENSE_LABELS]
    me_v = [defense["me"][k] for k in DEFENSE_LABELS]
    pa_v = [defense["partner"][k] for k in DEFENSE_LABELS]
    fig = go.Figure()
    fig.add_trace(go.Bar(name="Me", x=labels, y=me_v, marker_color="#4f8cff"))
    fig.add_trace(go.Bar(name="Partner", x=labels, y=pa_v, marker_color="#ff5a7e"))
    fig.update_layout(title="Defense signals (per 1000 msgs)", barmode="group",
                       height=320, template="plotly_white")
    return pio.to_html(fig, include_plotlyjs=False, full_html=False)


def _fig_rci(rci: float) -> str:
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=rci,
        title=dict(text="Resilience Composite Index", font=dict(size=16)),
        gauge=dict(
            axis=dict(range=[0, 100]),
            bar=dict(color="#7d5fff"),
            steps=[
                {"range": [0, 30], "color": "#ffe5e5"},
                {"range": [30, 60], "color": "#fff5e0"},
                {"range": [60, 80], "color": "#e0f5e0"},
                {"range": [80, 100], "color": "#c0ebc0"},
            ],
            threshold=dict(line=dict(color="#d9534f", width=3), thickness=0.8, value=60),
        ),
    ))
    fig.update_layout(height=260, margin=dict(l=20, r=20, t=50, b=20))
    return pio.to_html(fig, include_plotlyjs=False, full_html=False)


def render_external_report(result: dict, output_path: str | Path,
                             *, me_name: str = "Me", partner_name: str = "Partner") -> Path:
    output_path = Path(output_path)
    m = result["metrics"]
    fig_t = _fig_threat(m["threat_exposure"])
    fig_d = _fig_defense(m["defense"])
    fig_r = _fig_rci(m["rci"])

    kpis = f"""
    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">RCI</div><div class="v">{m['rci']}</div></div>
      <div class="kpi"><div class="lbl">Threat exposure</div><div class="v">{m['threat_exposure']['total']}</div></div>
      <div class="kpi"><div class="lbl">Events</div><div class="v">{m['n_events']}</div></div>
      <div class="kpi"><div class="lbl">Secure resp %</div><div class="v">{m['secure_resp_pct']}%</div></div>
      <div class="kpi"><div class="lbl">Me defense</div><div class="v">{m['defense']['me_score']}</div></div>
      <div class="kpi"><div class="lbl">Partner defense</div><div class="v">{m['defense']['partner_score']}</div></div>
    </div>
    """

    body = f"""
    {kpis}
    <div class="grid2">
      <div class="card">{fig_r}</div>
      <div class="card">{fig_t}</div>
    </div>
    <div class="card">{fig_d}</div>

    <div class="method">
      <b>RCI</b> = 0.35·defense_avg + 0.25·secure_response_% + 0.20·(100-suspicion) + 0.20·threat-defense-balance.
      Heuristic composite, not validated; use for relative comparison.
    </div>
    """
    header_bg = "linear-gradient(135deg,#2860c2 0%,#7d5fff 60%,#ff5a7e 100%)"
    html = html_page(
        f"External-Threat Resilience · {me_name} × {partner_name}",
        header_bg,
        f"RCI {m['rci']}/100 · {m['n_events']} threat events",
        body,
    )
    output_path.write_text(html, encoding="utf-8")
    return output_path
