"""Shared HTML/CSS chunks for renderers."""

BASE_CSS = """
*{box-sizing:border-box}
body{font-family:-apple-system,"PingFang SC","Microsoft YaHei",Segoe UI,Roboto,Arial,sans-serif;
     margin:0;padding:0;background:#f7f8fa;color:#222;line-height:1.65}
.wrap{max-width:1280px;margin:0 auto;padding:24px 20px 80px}
header.top{padding:36px 20px;text-align:center;color:#fff;box-shadow:0 2px 10px rgba(0,0,0,.08)}
header.top h1{margin:0;font-size:26px}
header.top .caption{opacity:.92;margin-top:6px;font-size:14px}
h2{font-size:22px;border-bottom:2px solid #e3e6eb;padding-bottom:8px;margin-top:36px;color:#2a3042}
h3{margin-top:22px;font-size:17px;color:#333}
.muted{color:#8a8f98;font-weight:400;font-size:13px}
.card{background:#fff;border-radius:10px;padding:16px;box-shadow:0 1px 3px rgba(0,0,0,.05);margin-bottom:14px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media (max-width:900px){.grid2{grid-template-columns:1fr}}
.kpi-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:12px 0 18px}
.kpi{background:#fff;border-radius:8px;padding:10px 12px;box-shadow:0 1px 2px rgba(0,0,0,.04);text-align:center}
.kpi .lbl{font-size:11px;color:#8a8f98;text-transform:uppercase;letter-spacing:.5px}
.kpi .v{font-size:20px;font-weight:700;margin-top:3px}
.tbl{width:100%;border-collapse:collapse;font-size:13px}
.tbl th,.tbl td{padding:6px 10px;border-bottom:1px solid #eef0f3;text-align:left}
.tbl th{background:#f3f5f8;color:#555}
.narrate{background:#fff;padding:16px 20px;border-left:3px solid #7d5fff;border-radius:6px;margin-bottom:16px}
.narrate ul{margin:0;padding-left:20px}
.narrate li{margin:6px 0}
.method{background:#fff8f0;padding:16px;border-left:3px solid #ff9b42;margin-top:22px;border-radius:6px;font-size:13px;color:#555}
footer{margin-top:50px;padding:16px;text-align:center;color:#888;font-size:12px}
"""

PLOTLY_CDN = '<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>'

def html_page(title: str, header_bg: str, caption: str, body: str, extra_css: str = "") -> str:
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
{PLOTLY_CDN}
<style>{BASE_CSS}{extra_css}
header.top{{background:{header_bg}}}
</style></head><body>
<header class="top">
  <h1>{title}</h1>
  <div class="caption">{caption}</div>
</header>
<div class="wrap">
{body}
</div>
<footer>Generated locally by <a href="https://github.com/marycollins6715569-alt/chatrel" style="color:#888">ChatRel</a></footer>
</body></html>
"""
