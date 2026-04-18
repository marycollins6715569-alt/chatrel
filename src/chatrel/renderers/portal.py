"""Portal / index HTML tying all reports together."""
from __future__ import annotations

from pathlib import Path

from chatrel.renderers.common import BASE_CSS


def render_portal(
    depth_metrics: dict,
    attachment_forecast: dict | None,
    conflict_events: dict | None,
    resilience_metrics: dict | None,
    output_path: str | Path,
    *,
    me_name: str = "Me",
    partner_name: str = "Partner",
) -> Path:
    output_path = Path(output_path)
    dm = depth_metrics
    ids_latest = dm["depth_ts"]["ids"][-1]
    ids_peak = max(dm["depth_ts"]["ids"])
    n_conflicts = (conflict_events or {}).get("stats", {}).get("n_events", 0)
    rci = (resilience_metrics or {}).get("metrics", {}).get("rci", 0)
    couple_label = ""
    pn = ""
    if attachment_forecast:
        couple_label = attachment_forecast["attachment"]["couple_dynamic"]["label"]
        pn = attachment_forecast["gottman"]["pn"]["overall_ratio"]

    reports = [
        ("📊", "Depth Report", "Sternberg + Knapp + Altman-Taylor · IDS over time.",
         "depth_report.html", f"IDS {ids_latest} / peak {ids_peak}", "#4f8cff"),
        ("🧬", "Attachment & Forecast", "ECR-R attachment + Gottman 5:1 + 12-week forecast + EWS.",
         "attachment_forecast_report.html", f"P:N {pn}:1 · {couple_label}", "#ff5a7e"),
        ("🔥", "Conflict-Repair", "Conflict events + repair patterns + monthly trends.",
         "conflict_report.html", f"{n_conflicts} events", "#d9534f"),
        ("🛡️", "External Resilience", "Poaching / jealousy / exclusivity / we-ness.",
         "resilience_report.html", f"RCI {rci}/100", "#5cb85c"),
        ("📖", "Memory Book", "Auto-curated highlights: firsts / sweet / deep / private lexicon.",
         "memory_book.html", "Archive", "#f0ad4e"),
    ]

    cards = "".join(
        f"""<a href="{r[3]}" class="report-card" style="--accent:{r[5]}">
          <div class="card-icon">{r[0]}</div>
          <div class="card-body">
            <h3>{r[1]}</h3>
            <p class="card-desc">{r[2]}</p>
            <div class="card-stat">{r[4]}</div>
          </div>
          <div class="card-arrow">→</div>
        </a>"""
        for r in reports
    )

    css = BASE_CSS + """
.hero{background:linear-gradient(135deg,#4f8cff,#7d5fff 45%,#ff5a7e);color:#fff;padding:50px 20px 40px;text-align:center}
.hero h1{margin:0;font-size:32px}
.hero .sub{font-size:17px;opacity:.95;margin-top:6px}
.hero-stats{display:flex;justify-content:center;gap:24px;flex-wrap:wrap;margin-top:20px}
.hero-stat{min-width:100px}
.hero-stat .v{font-size:26px;font-weight:700;display:block}
.hero-stat .l{font-size:11px;opacity:.85;text-transform:uppercase;letter-spacing:1px}
.report-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px;margin-top:20px}
.report-card{display:flex;align-items:center;gap:14px;background:#fff;border-radius:12px;padding:20px 22px;text-decoration:none;color:inherit;box-shadow:0 1px 4px rgba(0,0,0,.05);border-left:4px solid var(--accent)}
.report-card:hover{transform:translateY(-2px);box-shadow:0 6px 18px rgba(0,0,0,.08)}
.card-icon{font-size:32px}
.card-body{flex:1}
.card-body h3{margin:0 0 5px;font-size:17px}
.card-desc{margin:0 0 8px;color:#555;font-size:13px}
.card-stat{font-size:12px;color:var(--accent);font-weight:600;font-family:monospace}
.card-arrow{font-size:20px;color:#bbb}
"""

    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>ChatRel · {me_name} × {partner_name}</title><style>{css}</style></head><body>
<div class="hero">
  <h1>Relationship analytics portal</h1>
  <div class="sub">{me_name} × {partner_name}</div>
  <div class="hero-stats">
    <div class="hero-stat"><span class="v">{dm['total_text_msgs']:,}</span><span class="l">messages</span></div>
    <div class="hero-stat"><span class="v">{dm['span_days']}</span><span class="l">days</span></div>
    <div class="hero-stat"><span class="v">{ids_latest}</span><span class="l">IDS</span></div>
    <div class="hero-stat"><span class="v">{n_conflicts}</span><span class="l">conflicts</span></div>
    <div class="hero-stat"><span class="v">{rci}</span><span class="l">RCI</span></div>
  </div>
</div>
<div class="wrap">
  <div class="report-grid">{cards}</div>
  <footer>Generated locally by ChatRel</footer>
</div>
</body></html>
"""
    output_path.write_text(html, encoding="utf-8")
    return output_path
