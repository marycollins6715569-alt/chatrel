"""Memory-book HTML renderer."""
from __future__ import annotations

import json
from pathlib import Path

from chatrel.renderers.common import html_page


MB_CSS = """
body{background:#faf7f2;line-height:1.85;font-size:16px;
     font-family:"Source Han Serif","PingFang SC","Noto Serif SC",Georgia,serif}
.cover{background:linear-gradient(135deg,#f5d0d7 0%,#dbc4f0 50%,#c4d7f0 100%);
        padding:60px 20px 45px;text-align:center}
.cover h1{font-size:38px;margin:0 0 18px;font-weight:400;color:#4a3056;letter-spacing:2px}
.cover .names{font-size:22px;color:#6a4870}
.cover .dates{font-size:13px;color:#7a5a80;margin-top:16px;font-family:monospace}
.chapter{margin:50px 0;padding-top:16px;border-top:1px solid #dbc4f0}
.chapter-num{font-size:12px;color:#8a6a80;letter-spacing:3px;font-weight:500;margin-bottom:6px}
.chapter-title{font-size:26px;margin:0 0 12px;color:#4a3056;font-weight:500}
.chapter-intro{font-size:13px;color:#7a5a80;margin-bottom:24px;font-style:italic}
.msg{background:#fff;border-radius:10px;padding:12px 16px;margin:8px 0;
      box-shadow:0 1px 3px rgba(106,72,112,.06)}
.msg-meta{font-size:11px;color:#9a8a9a;margin-bottom:5px;font-family:monospace}
.role-me{color:#4f8cff;font-weight:700;margin-right:8px}
.role-ta{color:#ff5a7e;font-weight:700;margin-right:8px}
.first-card{background:#fff;border-radius:8px;padding:14px 18px;margin:10px 0;
              border-left:3px solid #dbc4f0}
.first-label{color:#6a4870;font-weight:600;font-size:13px}
.first-day{color:#9a8a9a;font-family:monospace;font-size:11px;margin:3px 0}
.cloud{padding:22px 12px;text-align:center;line-height:2.6;background:#fff;border-radius:10px}
.chip{display:inline-block;margin:3px 8px;color:#6a4870;font-weight:500}
.search-box{padding:10px 0 18px;background:#faf7f2;border-bottom:1px dashed #dcc8d2;
             position:sticky;top:0;z-index:10}
.search-input{width:100%;padding:11px 15px;border:1.5px solid #dbc4f0;border-radius:8px;
               font-size:15px;background:#fff}
.search-input:focus{outline:none;border-color:#6a4870}
.search-result{max-height:380px;overflow-y:auto;margin-top:10px;background:#fff;
                 border-radius:8px;padding:6px;display:none}
.search-result.visible{display:block}
.search-hit{padding:6px 10px;border-bottom:1px solid #f0e5dc;font-size:13px}
mark{background:#fff4a3;padding:0 2px}
"""


def _render_msgs(msgs: list[dict], show_date: bool = True) -> str:
    def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    out = []
    for m in msgs:
        when = m.get("when", "")
        if not show_date and " " in when:
            when = when.split(" ")[1]
        role = m.get("role", "")
        role_cls = "role-me" if role == "me" else "role-ta"
        role_name = "Me" if role == "me" else "Partner"
        out.append(
            f'<div class="msg"><div class="msg-meta">'
            f'<span class="{role_cls}">{role_name}</span>{when}'
            f'</div><div>{esc(m["text"])}</div></div>'
        )
    return "\n".join(out)


def render_memory_book(data: dict, output_path: str | Path,
                         *, me_name: str = "Me", partner_name: str = "Partner") -> Path:
    output_path = Path(output_path)
    ch = data["chapters"]

    meet = _render_msgs(ch["meet"])
    sweet = _render_msgs(ch["sweet"])
    declare = _render_msgs(ch["declare"])
    deep = _render_msgs(ch["deep"])
    laugh = _render_msgs(ch["laugh"])

    firsts_html = "".join(
        f'<div class="first-card"><div class="first-label">{f["label"]}</div>'
        f'<div class="first-day">Day {f["day"]} · {f["when"]}</div>'
        f'<div>{"Me" if f["role"]=="me" else "Partner"}: {f["text"]}</div></div>'
        for f in ch["firsts"]
    )

    pl = ch.get("private_lexicon") or []
    if pl:
        mx = pl[0]["count"]; mn = pl[-1]["count"] if pl else 1
        chips = "".join(
            f'<span class="chip" style="font-size:{14 + (w["count"]-mn)/max(mx-mn,1)*20:.1f}px" '
            f'title="{w["count"]} times · ratio {w["ratio"]}×">{w["word"]}</span>'
            for w in pl
        )
        private_html = f'<div class="cloud">{chips}</div>'
    else:
        private_html = "<i>not enough data</i>"

    search_json = json.dumps(data["search_data"], ensure_ascii=False, separators=(",", ":"))

    body = f"""
    <div class="cover">
      <h1>Memory Book</h1>
      <div class="names">{me_name} × {partner_name}</div>
      <div class="dates">{data['first_day']} → {data['last_day']} · {data['span_days']} days</div>
    </div>

    <div class="search-box">
      <input type="text" class="search-input" id="q" placeholder="🔎 Search any keyword..." oninput="doSearch()">
      <div class="search-result" id="sr"></div>
    </div>

    <section class="chapter">
      <div class="chapter-num">CHAPTER ONE</div>
      <h2 class="chapter-title">Meeting</h2>
      <div class="chapter-intro">Early-phase sampling from the first 300 messages.</div>
      {meet}
    </section>

    <section class="chapter">
      <div class="chapter-num">CHAPTER TWO</div>
      <h2 class="chapter-title">Every first time</h2>
      {firsts_html}
    </section>

    <section class="chapter">
      <div class="chapter-num">CHAPTER THREE</div>
      <h2 class="chapter-title">Sweetest moments</h2>
      {sweet}
    </section>

    <section class="chapter">
      <div class="chapter-num">CHAPTER FOUR</div>
      <h2 class="chapter-title">Most striking declarations</h2>
      {declare}
    </section>

    <section class="chapter">
      <div class="chapter-num">CHAPTER FIVE</div>
      <h2 class="chapter-title">Deepest disclosures</h2>
      <div class="chapter-intro">Altman-Taylor core layer: vulnerable self-disclosure.</div>
      {deep}
    </section>

    <section class="chapter">
      <div class="chapter-num">CHAPTER SIX</div>
      <h2 class="chapter-title">Laughter</h2>
      {laugh}
    </section>

    <section class="chapter">
      <div class="chapter-num">CHAPTER SEVEN</div>
      <h2 class="chapter-title">Private lexicon</h2>
      <div class="chapter-intro">Words frequent here, rare in your baseline chats (couple idiosyncratic code).</div>
      {private_html}
    </section>

    <script>
    const SEARCH_DATA = {search_json};
    function escapeHTML(s){{return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}}
    function highlight(t, q){{
      if(!q) return escapeHTML(t);
      const esc = q.replace(/[.*+?^${{}}()|[\\]\\\\]/g, '\\\\$&');
      return escapeHTML(t).replace(new RegExp('('+esc+')', 'gi'), '<mark>$1</mark>');
    }}
    let _t;
    function doSearch(){{clearTimeout(_t);_t=setTimeout(_go,150);}}
    function _go(){{
      const q=document.getElementById('q').value.trim();
      const sr=document.getElementById('sr');
      if(!q){{sr.classList.remove('visible');return;}}
      const qL=q.toLowerCase();
      const hits=SEARCH_DATA.filter(m=>m.x.toLowerCase().includes(qL)).slice(0,120);
      sr.innerHTML=hits.map(m=>`<div class="search-hit"><span style="color:#aaa;font-family:monospace;font-size:11px;margin-right:6px">${{m.t}}</span><span style="color:${{m.r==='me'?'#4f8cff':'#ff5a7e'}};font-weight:700;margin-right:6px">${{m.r==='me'?'Me':'Partner'}}</span>${{highlight(m.x,q)}}</div>`).join('');
      sr.classList.add('visible');
    }}
    </script>
    """
    html = html_page(
        f"Memory Book · {me_name} × {partner_name}",
        "linear-gradient(135deg,#f5d0d7,#dbc4f0,#c4d7f0)",
        f"{data['span_days']} days · {data['total_text']:,} messages",
        body,
        extra_css=MB_CSS,
    )
    output_path.write_text(html, encoding="utf-8")
    return output_path
