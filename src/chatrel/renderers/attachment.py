"""Attachment + forecast report renderer."""
from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio

from chatrel.renderers.common import html_page


def _fig_attach_scatter(cls: dict) -> str:
    fig = go.Figure()
    fig.add_shape(type="rect", x0=0, y0=50, x1=50, y1=100,
                   fillcolor="rgba(100,200,100,0.12)", line=dict(width=0))
    fig.add_shape(type="rect", x0=50, y0=50, x1=100, y1=100,
                   fillcolor="rgba(255,180,80,0.12)", line=dict(width=0))
    fig.add_shape(type="rect", x0=0, y0=0, x1=50, y1=50,
                   fillcolor="rgba(100,150,255,0.12)", line=dict(width=0))
    fig.add_shape(type="rect", x0=50, y0=0, x1=100, y1=50,
                   fillcolor="rgba(255,120,120,0.12)", line=dict(width=0))
    anns = [
        dict(x=25, y=97, text="Secure", showarrow=False, font=dict(size=12, color="#2a7a2a")),
        dict(x=75, y=97, text="Anxious", showarrow=False, font=dict(size=12, color="#b87a1a")),
        dict(x=25, y=3, text="Dismissing-Avoidant", showarrow=False, font=dict(size=12, color="#2a5aba")),
        dict(x=75, y=3, text="Fearful-Avoidant", showarrow=False, font=dict(size=12, color="#b02a2a")),
    ]
    for role, color in [("me", "#4f8cff"), ("partner", "#ff5a7e")]:
        a = cls[role]["anxiety_score"]
        v = cls[role]["avoidance_score"]
        fig.add_trace(go.Scatter(
            x=[a], y=[100 - v], mode="markers+text",
            marker=dict(size=28, color=color, line=dict(width=3, color="#fff")),
            text=["Me" if role == "me" else "Partner"],
            textposition="top center", textfont=dict(size=13, color=color),
            name=f"{role} · {cls[role]['style_label']}",
        ))
    fig.update_layout(
        title="Attachment 2D map (Bartholomew & Horowitz)",
        xaxis=dict(title="Anxiety →", range=[0, 100]),
        yaxis=dict(title="← Avoidance (higher = less avoidant)", range=[0, 100]),
        height=480, template="plotly_white", annotations=anns,
    )
    fig.add_shape(type="line", x0=50, y0=0, x1=50, y1=100,
                   line=dict(color="#bbb", dash="dash", width=1))
    fig.add_shape(type="line", x0=0, y0=50, x1=100, y1=50,
                   line=dict(color="#bbb", dash="dash", width=1))
    return pio.to_html(fig, include_plotlyjs=False, full_html=False)


def _fig_forecast(metric_name: str, past_weeks, past_values, future_dates, fc, color) -> str:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=past_weeks, y=past_values, name="Past",
                              line=dict(color=color, width=2.5)))
    fig.add_trace(go.Scatter(x=future_dates, y=fc["optimistic"], name="Optimistic",
                              line=dict(color="#5cb85c", width=2, dash="dot")))
    fig.add_trace(go.Scatter(x=future_dates, y=fc["base"], name="Base",
                              line=dict(color=color, width=3, dash="dash")))
    fig.add_trace(go.Scatter(x=future_dates, y=fc["pessimistic"], name="Pessimistic",
                              line=dict(color="#d9534f", width=2, dash="dot")))
    fig.update_layout(
        title=f"{metric_name} · 12-week forecast",
        height=300, template="plotly_white", hovermode="x unified",
        yaxis=dict(range=[0, 100]),
    )
    return pio.to_html(fig, include_plotlyjs=False, full_html=False)


def _fig_gottman(gottman: dict) -> str:
    pn = gottman["pn"]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=pn["weeks"], y=pn["pos"], name="Positive", marker_color="#5cb85c"))
    fig.add_trace(go.Bar(x=pn["weeks"], y=[-n for n in pn["neg"]], name="Negative",
                         marker_color="#d9534f"))
    fig.add_trace(go.Scatter(x=pn["weeks"], y=pn["ratio_clip"], name="P:N ratio (right)",
                              yaxis="y2", line=dict(color="#333", width=2.5)))
    fig.add_hline(y=5, line_dash="dot", line_color="#5cb85c",
                   annotation_text="Gottman 5:1", yref="y2")
    fig.update_layout(
        title="Gottman positive-to-negative ratio (weekly)",
        height=340, template="plotly_white",
        yaxis=dict(title="word count (pos↑ / neg↓)"),
        yaxis2=dict(title="ratio", overlaying="y", side="right", range=[0, 20]),
    )
    return pio.to_html(fig, include_plotlyjs=False, full_html=False)


def render_attachment_report(af: dict, depth_metrics: dict, output_path: str | Path,
                               *, me_name: str = "Me", partner_name: str = "Partner") -> Path:
    output_path = Path(output_path)
    cls = af["attachment"]["classification"]
    dyn = af["attachment"]["couple_dynamic"]
    fc = af["forecast"]

    fig_att = _fig_attach_scatter(cls)
    past_w = depth_metrics["depth_ts"]["weeks"]
    fig_ids = _fig_forecast("IDS", past_w, depth_metrics["depth_ts"]["ids"],
                              af["future_weeks"], fc["ids"], "#111")
    fig_i = _fig_forecast("Intimacy", past_w, depth_metrics["depth_ts"]["intimacy"],
                           af["future_weeks"], fc["intimacy"], "#4f8cff")
    fig_p = _fig_forecast("Passion", past_w, depth_metrics["depth_ts"]["passion"],
                           af["future_weeks"], fc["passion"], "#ff5a7e")
    fig_c = _fig_forecast("Commitment", past_w, depth_metrics["depth_ts"]["commitment"],
                           af["future_weeks"], fc["commitment"], "#7d5fff")
    fig_g = _fig_gottman(af["gottman"])

    me_s = cls["me"]
    p_s = cls["partner"]

    kpis = f"""
    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">Me anxiety</div><div class="v">{me_s['anxiety_score']}</div></div>
      <div class="kpi"><div class="lbl">Me avoidance</div><div class="v">{me_s['avoidance_score']}</div></div>
      <div class="kpi"><div class="lbl">Partner anxiety</div><div class="v">{p_s['anxiety_score']}</div></div>
      <div class="kpi"><div class="lbl">Partner avoidance</div><div class="v">{p_s['avoidance_score']}</div></div>
      <div class="kpi"><div class="lbl">P:N ratio</div><div class="v">{af['gottman']['pn']['overall_ratio']}:1</div></div>
    </div>
    """

    body = f"""
    <div class="narrate">
      <h3 style="margin-top:0">Classification</h3>
      <p><b>Me</b>: {me_s['style_label']}<br>
      <b>Partner</b>: {p_s['style_label']}<br>
      <b>Pair type</b>: {dyn['label']} — {dyn['narrative']}</p>
    </div>

    {kpis}

    <h2>Attachment 2D map</h2>
    <div class="card">{fig_att}</div>

    <h2>12-week forecast</h2>
    <div class="grid2">
      <div class="card">{fig_ids}</div>
      <div class="card">{fig_i}</div>
    </div>
    <div class="grid2">
      <div class="card">{fig_p}</div>
      <div class="card">{fig_c}</div>
    </div>

    <h2>Gottman 5:1 magic ratio</h2>
    <div class="card">{fig_g}</div>

    <div class="method">
      <b>Methodology</b>: Bartholomew &amp; Horowitz (1991) four-category attachment ·
      Fraley et al. (2000) ECR-R dimensions · Gottman (1994) Four Horsemen + magic ratio ·
      Scheffer et al. (2009) critical slowing early-warning signals.
      Forecasts are <b>damped linear extrapolation with mean reversion</b>, not Bayesian —
      treat as trend scenarios, not probabilistic predictions.
    </div>
    """
    header_bg = "linear-gradient(135deg,#4f8cff 0%,#7d5fff 50%,#ff5a7e 100%)"
    html = html_page(
        f"Attachment & Forecast · {me_name} × {partner_name}",
        header_bg,
        f"{me_s['style_label']} × {p_s['style_label']} · {dyn['label']}",
        body,
    )
    output_path.write_text(html, encoding="utf-8")
    return output_path
