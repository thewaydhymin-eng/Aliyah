"""Review pages for a new week: the Aliyah preview (all 7 days open) and the WhatsApp + Telegram copy page.
Usage (from the repo root):
  python3 tools/weekly/pages.py WEEK.json WA.json TG_DIR OUT_DIR [FB.json]
FB.json comes from tools/weekly/fb.py and adds the Facebook tab (post + first comment).
TG_DIR holds tg-YYYY-MM-DD.txt files from:  ALIYAH_DATE=... node tools/telegram.js preview  (with WEEK.json copied into data/)."""
import json, sys, html, re, datetime, os

week_f, wa_f, tg_dir, out = sys.argv[1:5]
fb = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else []
week = json.load(open(week_f)); wa = json.load(open(wa_f))
import re as _re
P = week[0]["parashah"]; slug = _re.sub(r"[^a-z0-9]+", "-", P.lower()).strip("-")
R = lambda f: open("src/" + f).read()

# ── 1. Aliyah preview: the live widget with every day open ──
js = R("widget.js").replace("var today; try{", 'var today="9999-12-31"; if(0) try{')
assert "9999" in js
open(f"{out}/{slug}-preview.html", "w").write(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{P} Aliyot Preview</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700&family=Cantarell:ital,wght@0,400;0,700;1,400&display=swap">
<style>body{{margin:0;background:#f4efe6;padding:16px}}.note{{max-width:860px;margin:0 auto 14px;font:15px/1.5 Cantarell,sans-serif;color:#4a4038}}{R("widget.css")}</style></head><body>
<p class="note"><b>Parashat {P} {week[0]["year"]}: review copy.</b> Tap days 1–7 and switch English / Afrikaans. Not live yet.</p>
<div id="tw-aliyah-root">{R("widget.html")}</div>
<script>(function(){{var BASE="https://thewaydhymin-eng.github.io/Aliyah";var ALIYOT={json.dumps(week, ensure_ascii=False)};
{js}
}})();</script></body></html>''')

# ── 2. WhatsApp + Telegram copy page ──
def tg_messages(date):
    t = open(f"{tg_dir}/tg-{date}.txt").read()
    parts = re.split(r"\n?----- message \d+ \((\d+) characters\) -----\n", t)
    return [(int(parts[i]), parts[i + 1].strip()) for i in range(1, len(parts), 2)]

days = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Shabbat"]
css = ''':root{--bg:#f4efe6;--card:#fff;--ink:#221c17;--muted:#6b625a;--gold:#a67c2e;--rule:#e7e0d6}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#17130f;--card:#211b16;--ink:#f1e9dc;--muted:#b4a793;--rule:#3a3129}}
:root[data-theme="dark"]{--bg:#17130f;--card:#211b16;--ink:#f1e9dc;--muted:#b4a793;--rule:#3a3129}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{max-width:1000px;margin:0 auto;padding:24px 16px 48px}h1{font:700 26px/1.2 Georgia,serif;margin:0 0 6px}.lead{color:var(--muted);margin:0 0 18px}
.tabs{display:flex;gap:8px;margin:0 0 22px}.tabs button{background:var(--card);color:var(--ink);border:1px solid var(--rule)}.tabs button[aria-pressed="true"]{background:var(--gold);color:#fff;border-color:var(--gold)}
.day{margin:0 0 28px}.day h2{font:700 19px Georgia,serif;margin:0 0 10px;border-top:2px solid var(--gold);padding-top:12px}.day h2 span{font:14px system-ui,sans-serif;color:var(--muted);margin-left:8px}
.pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:14px}
.msg{background:var(--card);border:1px solid var(--rule);border-radius:12px;padding:12px 14px;min-width:0}
.top{display:flex;align-items:center;gap:10px;margin-bottom:8px}.top small{color:var(--muted);margin-left:auto}
button{font:600 14px system-ui,sans-serif;border:0;border-radius:99px;padding:7px 16px;background:#25d366;color:#fff;cursor:pointer}
pre,.tg{white-space:pre-wrap;word-wrap:break-word;font:15px/1.5 system-ui,sans-serif;margin:0}
.auto{font-size:13px;color:var(--muted);margin:0 0 8px}[hidden]{display:none}'''
body = f'''<div class="wrap"><h1>Parashat {html.escape(P)} · WhatsApp, Telegram{" and Facebook" if fb else ""}</h1>
<p class="lead">WhatsApp: tap Copy and paste into WhatsApp. Telegram posts go out by themselves early each morning once the week is live; copy one here only if you want to post it by hand.</p>
<div class="tabs"><button type="button" data-tab="wa" aria-pressed="true">WhatsApp</button><button type="button" data-tab="tg" aria-pressed="false">Telegram</button>{'<button type="button" data-tab="fb" aria-pressed="false">Facebook</button>' if fb else ""}</div>'''
wa_html, tg_html, fb_html = "", "", ""
for a in week:
    n = a["aliyah"]; d = datetime.date.fromisoformat(a["date"])
    head = f'<h2>Aliyah {n} · {html.escape(a["en"]["title"])}<span>{days[n-1]} {d.day} {d.strftime("%B")}</span></h2>'
    pair = ""
    for L, lab in (("en", "English"), ("af", "Afrikaans")):
        x = [m for m in wa if m["n"] == n and m["lang"] == L][0]; i = f"w{n}{L}"
        pair += f'<div class="msg"><div class="top"><b>{lab}</b><small>{len(x["text"])} / 700</small><button type="button" data-c="{i}">Copy</button></div><pre id="{i}">{html.escape(x["text"])}</pre></div>'
    wa_html += f'<section class="day">{head}<div class="pair">{pair}</div></section>'
    msgs = tg_messages(a["date"]); pair = ""
    for k, (chars, text) in enumerate(msgs):
        i = f"t{n}{k}"; lab = ("English", "Afrikaans")[k] if len(msgs) == 2 else f"Message {k + 1}"
        pair += f'<div class="msg"><div class="top"><b>{lab}</b><small>{chars} characters</small><button type="button" data-c="{i}">Copy</button></div><div class="tg" id="{i}">{text}</div></div>'
    tg_html += f'<section class="day">{head}<p class="auto">Posted automatically with the day’s English and Afrikaans cards.</p><div class="pair">{pair}</div></section>'
    for x in [m for m in fb if m["n"] == n]:
        pair = ""
        for i, lab, text in ((f"f{n}p", "1. Post, with the English and Afrikaans cards", x["caption"]), (f"f{n}c", "2. First comment, straight after posting", x["comment"])):
            pair += f'<div class="msg"><div class="top"><b>{lab}</b><button type="button" data-c="{i}" style="margin-left:auto">Copy</button></div><pre id="{i}">{html.escape(text)}</pre></div>'
        fb_html += f'<section class="day">{head}<div class="pair">{pair}</div></section>'
body += f'<div id="wa">{wa_html}</div><div id="tg" hidden>{tg_html}</div>{f"<div id=fb hidden>{fb_html}</div>" if fb else ""}</div>'
script = '''<script>document.querySelectorAll("[data-c]").forEach(function(b){b.addEventListener("click",function(){var el=document.getElementById(b.dataset.c);function done(){b.textContent="Copied";setTimeout(function(){b.textContent="Copy"},1500)}
function sel(){var r=document.createRange();r.selectNodeContents(el);var s=getSelection();s.removeAllRanges();s.addRange(r);try{document.execCommand("copy");done()}catch(e){}}
if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(el.textContent).then(done,sel)}else sel()})});
document.querySelectorAll("[data-tab]").forEach(function(b){b.addEventListener("click",function(){document.querySelectorAll("[data-tab]").forEach(function(x){x.setAttribute("aria-pressed",x===b);document.getElementById(x.dataset.tab).hidden=x!==b})})});</script>'''
open(f"{out}/{slug}-messages.html", "w").write(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{P} WhatsApp and Telegram</title><meta name="claude:search" content="WhatsApp, Telegram and Facebook texts for one week of daily Aliyah readings, in English and Afrikaans, one section per day. Each message has a Copy button. Tabs switch between WhatsApp, Telegram and, where included, Facebook. Like a social media posting sheet."><style>{css}</style></head><body>{body}{script}</body></html>')
print("wrote", f"{out}/{slug}-preview.html", f"{out}/{slug}-messages.html")
