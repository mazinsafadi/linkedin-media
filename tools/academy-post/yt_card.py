#!/usr/bin/env python3
"""Arabic Facebook card (1080x1350) that presents a video from Mazin's YouTube channel
«جسر المعرفة» in the Academy look: an illustrated "video" card with AI effects instead of a
photo, then the title block, chips and the standard footer. No faces, no photo needed.

usage: yt_card.py OUT.jpg [KEY]   (KEY from VIDEOS below; add an entry for each new video)"""
import re
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ICONS = HERE / "node_modules/lucide-static/icons"

VIDEOS = {
    # Wed 9 Dec 2026
    "agi": dict(
        kicker="من قناة جسر المعرفة على يوتيوب",
        title="الذكاء الاصطناعي العام",
        sub="مفترق طرق بين التعايش والسيطرة",
        duration="2:44",
        left=("handshake", "التعايش"),      # teal branch
        right=("lock", "السيطرة"),          # amber branch
        node="الذكاء الاصطناعي العام",
        chips=[("sparkles", "الإمكانيات", ""), ("mountain", "التحديات", "am"), ("scale", "الأسئلة الأخلاقية", "")],
    ),
    # Tue 15 Dec 2026 (YMw8-9DcVtw)
    "riemann": dict(
        kicker="من قناة جسر المعرفة على يوتيوب",
        title="لغز عمره 167 سنة",
        sub="هل حلَّه الذكاء الاصطناعي؟",
        duration="2:49",
        left=("sigma", "الأعداد الأولية"),
        right=("brain-circuit", "الذكاء الاصطناعي"),
        node="فرضية ريمان",
        chips=[("calculator", "الرياضيات", ""), ("lightbulb", "الفضول العلمي", "am"), ("infinity", "أسرار الأعداد", "")],
    ),
    # Tue 22 Dec 2026 (f3n7K3N9kKY)
    "mammoth": dict(
        kicker="من قناة جسر المعرفة على يوتيوب",
        title="هل يعود الماموث؟",
        sub="مشروع علمي لإحياء الفيل الصوفي العملاق",
        duration="2:32",
        left=("dna", "علم الجينات"),
        right=("brain-circuit", "الذكاء الاصطناعي"),
        node="الماموث الصوفي",
        chips=[("microscope", "علوم الحياة", ""), ("snowflake", "العصر الجليدي", "am"), ("lightbulb", "فضول علمي", "")],
    ),
}
VIDEO = VIDEOS["agi"]


def icon(name):
    s = (ICONS / f"{name}.svg").read_text()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    return s.replace('width="24"', 'width="100%"').replace('height="24"', 'height="100%"').replace('class="lucide', 'class="lu lucide')


def head_css():
    src = (HERE / "post_fb-light.html").read_text()
    return src[: src.index("</style>")]


EXTRA = """
.vcard{position:absolute;left:64px;top:180px;width:952px;height:660px;border-radius:44px;overflow:hidden;border:2px solid rgba(46,230,197,.7);
  box-shadow:0 0 0 8px rgba(46,230,197,.08),0 30px 80px rgba(0,0,0,.55),0 0 60px rgba(46,230,197,.25);
  background:radial-gradient(520px 360px at 50% 46%,rgba(46,230,197,.20),rgba(46,230,197,0) 70%),radial-gradient(420px 300px at 88% 10%,rgba(255,181,71,.14),rgba(255,181,71,0) 70%),linear-gradient(180deg,#0E1D42,#081230)}
.vcard svg.ill{position:absolute;left:0;top:0}
.node{position:absolute;border-radius:50%;display:flex;align-items:center;justify-content:center;transform:translate(-50%,-50%);color:#fff;border:2.5px solid rgba(255,255,255,.92)}
.node span{width:48%;height:48%;display:block;filter:drop-shadow(0 0 7px rgba(255,255,255,.95))}
.node.t{background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.34),rgba(46,230,197,.42) 46%,rgba(11,21,48,.9) 100%);box-shadow:0 0 0 8px rgba(46,230,197,.18),0 0 44px rgba(46,230,197,.9)}
.node.a{background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.36),rgba(255,181,71,.48) 46%,rgba(11,21,48,.9) 100%);box-shadow:0 0 0 8px rgba(255,181,71,.2),0 0 44px rgba(255,181,71,.9)}
.play{position:absolute;left:476px;top:318px;width:176px;height:176px;transform:translate(-50%,-50%);border-radius:50%;display:flex;align-items:center;justify-content:center;
  background:radial-gradient(circle at 36% 30%,rgba(255,255,255,.55),rgba(46,230,197,.75) 44%,rgba(11,90,100,.95) 100%);border:3px solid #fff;
  box-shadow:0 0 0 12px rgba(46,230,197,.20),0 0 0 26px rgba(46,230,197,.08),0 0 70px rgba(46,230,197,.95)}
.play span{width:44%;height:44%;margin-left:9%;display:block;color:#0B1530}
.play span svg{fill:#0B1530}
.tag{position:absolute;display:flex;align-items:center;gap:10px;padding:8px 18px;border-radius:14px;background:rgba(6,14,32,.82);border:1.8px solid rgba(46,230,197,.95);
  color:#fff;font-size:28px;font-weight:700;white-space:nowrap;box-shadow:0 0 22px rgba(46,230,197,.45);transform:translate(-50%,0)}
.tag.am{border-color:rgba(255,181,71,.95);box-shadow:0 0 22px rgba(255,181,71,.45)}
.tag .dot{width:10px;height:10px;border-radius:50%;background:#2EE6C5;box-shadow:0 0 8px #2EE6C5}
.tag.am .dot{background:#FFB547;box-shadow:0 0 8px #FFB547}
.bar{position:absolute;left:44px;right:44px;bottom:34px;height:46px;display:flex;align-items:center;gap:18px;direction:ltr}
.bar .vic{width:34px;height:34px;color:#7FF2DD;display:block;flex:none}
.bar .track{flex:1;height:8px;border-radius:8px;background:rgba(169,182,211,.28);position:relative}
.bar .fill{position:absolute;left:0;top:0;bottom:0;width:34%;border-radius:8px;background:linear-gradient(90deg,#2EE6C5,#7FF2DD);box-shadow:0 0 14px rgba(46,230,197,.9)}
.bar .knob{position:absolute;left:34%;top:50%;width:24px;height:24px;margin:-12px 0 0 -12px;border-radius:50%;background:#fff;box-shadow:0 0 14px rgba(46,230,197,1)}
.bar .time{font-family:"Grotesk",sans-serif;font-weight:700;font-size:28px;color:#F2F5FA}
.badge{position:absolute;top:30px;left:50%;transform:translateX(-50%);white-space:nowrap;display:flex;align-items:center;gap:10px;padding:8px 16px;border-radius:14px;background:rgba(255,181,71,.16);border:1.8px solid rgba(255,181,71,.95);color:#fff;font-size:26px;font-weight:700}
.badge i{width:30px;height:30px;display:block;color:#FFB547}
[dir=rtl] .vtext{top:868px}
.vtext h1{font-size:88px}
.subline{margin:6px 0 0;font-size:44px;font-weight:600;color:#C9D3E6;line-height:1.3}
"""


def build(out):
    v = VIDEO
    W, H = 952, 660
    # roads: from the bottom centre up to the play button, then two curved branches
    fx, fy = 476, 318
    L, R = (150, 150), (802, 150)
    import random
    random.seed(7)
    stars = "".join(f'<circle cx="{random.uniform(20, W - 20):.1f}" cy="{random.uniform(20, H - 120):.1f}" r="{random.uniform(1.2, 2.6):.1f}" fill="#BFFCEF" opacity="{random.uniform(.35, .9):.2f}"/>' for _ in range(38))
    pts = [(90, 300), (210, 250), (300, 380), (640, 380), (760, 260), (870, 330), (380, 520), (580, 520)]
    links = "".join(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#2EE6C5" stroke-opacity=".28" stroke-width="1.4"/>' for a, b in zip(pts, pts[1:]))
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#7FF2DD" opacity=".75"/>' for x, y in pts)
    grid = ('<defs><pattern id="g" width="44" height="44" patternUnits="userSpaceOnUse"><path d="M44 0H0V44" fill="none" stroke="#2EE6C5" stroke-opacity=".07" stroke-width="1"/></pattern>'
            '<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            '<linearGradient id="rl" x1="1" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#2EE6C5" stop-opacity=".55"/><stop offset="1" stop-color="#2EE6C5" stop-opacity=".95"/></linearGradient>'
            '<linearGradient id="rr" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#FFB547" stop-opacity=".55"/><stop offset="1" stop-color="#FFB547" stop-opacity=".95"/></linearGradient></defs>')
    roadL = f"M{fx} {fy} C {fx - 120} {fy - 40}, {L[0] + 150} {L[1] + 120}, {L[0]} {L[1]}"
    roadR = f"M{fx} {fy} C {fx + 120} {fy - 40}, {R[0] - 150} {R[1] + 120}, {R[0]} {R[1]}"
    stem = f"M{fx} {H - 90} L {fx} {fy}"
    roads = (f'<path d="{stem}" stroke="#A9B6D3" stroke-opacity=".35" stroke-width="34" fill="none" stroke-linecap="round"/>'
             f'<path d="{stem}" stroke="#F2F5FA" stroke-opacity=".7" stroke-width="3" stroke-dasharray="14 14" fill="none"/>'
             f'<path d="{roadL}" stroke="url(#rl)" stroke-width="26" fill="none" stroke-linecap="round" filter="url(#glow)" opacity=".85"/>'
             f'<path d="{roadL}" stroke="#F2F5FA" stroke-opacity=".75" stroke-width="3" stroke-dasharray="12 12" fill="none"/>'
             f'<path d="{roadR}" stroke="url(#rr)" stroke-width="26" fill="none" stroke-linecap="round" filter="url(#glow)" opacity=".85"/>'
             f'<path d="{roadR}" stroke="#F2F5FA" stroke-opacity=".75" stroke-width="3" stroke-dasharray="12 12" fill="none"/>')
    sparkle = lambda x, y, s, c: f'<path d="M{x} {y - s} Q{x} {y} {x + s} {y} Q{x} {y} {x} {y + s} Q{x} {y} {x - s} {y} Q{x} {y} {x} {y - s}Z" fill="{c}" opacity=".9"/>'
    sparks = "".join(sparkle(x, y, s, c) for x, y, s, c in ((300, 120, 11, "#FFD79A"), (640, 96, 9, "#7FF2DD"), (120, 470, 10, "#ffffff"), (850, 470, 12, "#FFD79A"), (560, 210, 8, "#ffffff"), (380, 470, 7, "#7FF2DD")))
    ill = (f'<svg class="ill" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{grid}<rect width="{W}" height="{H}" fill="url(#g)"/>'
           f'{stars}<g>{links}{dots}</g>{roads}{sparks}</svg>')
    nodes = (f'<div class="node t" style="left:{L[0]}px;top:{L[1]}px;width:128px;height:128px"><span>{icon(v["left"][0])}</span></div>'
             f'<div class="node a" style="left:{R[0]}px;top:{R[1]}px;width:128px;height:128px"><span>{icon(v["right"][0])}</span></div>'
             f'<div class="tag" style="left:{L[0]}px;top:{L[1] + 82}px"><b class="dot"></b>{v["left"][1]}</div>'
             f'<div class="tag am" style="left:{R[0]}px;top:{R[1] + 82}px"><b class="dot"></b>{v["right"][1]}</div>'
             f'<div class="play"><span>{icon("play")}</span></div>'
             f'<div class="tag" style="left:{fx}px;top:{fy + 104}px"><b class="dot"></b>{v["node"]}</div>')
    bar = (f'<div class="bar"><i class="vic">{icon("video")}</i><div class="track"><div class="fill"></div><div class="knob"></div></div>'
           f'<span class="time">{v["duration"]}</span></div>')
    badge = f'<div class="badge"><i>{icon("clock")}</i><span>فيديو · <span class="lat">{v["duration"]}</span> دقيقة</span></div>'
    chips = "".join(f'<span class="chip {c}"><i>{icon(n)}</i>{t}</span>' for n, t, c in v["chips"])
    html = (head_css() + EXTRA + "</style></head><body>\n<div id=\"stage\" dir=\"rtl\">\n"
            '  <div class="bgglow"></div><svg class="motif" aria-hidden="true" width="620" height="620" viewBox="0 0 620 620"><g fill="none" stroke="#182A57" stroke-width="2"><circle cx="310" cy="310" r="300"/><circle cx="310" cy="310" r="225"/><circle cx="310" cy="310" r="150"/><path d="M310 10 V160 M310 460 V610 M10 310 H160 M460 310 H610"/><path d="M98 98 L204 204 M522 98 L416 204 M98 522 L204 416 M522 522 L416 416"/></g></svg>\n'
            '  <header><div class="brand"><div class="logo"><img src="logo.png" alt=""></div>'
            '<div class="names"><span class="n1">AI Academy MENA</span><span class="n2">أكاديمية الذكاء الاصطناعي</span></div></div></header>\n'
            f'  <div class="vcard">{ill}{nodes}{bar}{badge}</div>\n'
            f'  <section class="text vtext"><div class="kicker">{v["kicker"]}</div><h1>{v["title"]}</h1>'
            f'<div class="subline">{v["sub"]}</div><div class="chips">{chips}</div></section>\n'
            '  <footer><div class="rule"></div><div class="row"><span class="cta">للتواصل <b class="lat">054-878-8550</b></span><span class="site lat">aiaj.xyz</span></div></footer>\n'
            "</div></body></html>")
    page = HERE / "yt_card.built.html"
    page.write_text(html)
    png = HERE / "out" / "yt_card.png"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto(f"file://{page}")
        pg.wait_for_timeout(600)
        over = pg.evaluate("""() => { const s=document.querySelector('#stage').getBoundingClientRect(); const bad=[];
          for (const el of document.querySelectorAll('.text h1,.text .subline,.chips,.kicker')) { const r=el.getBoundingClientRect(); if (r.right>s.right-60||r.left<s.left+60) bad.push(el.className||el.tagName); }
          const t=document.querySelector('.chips').getBoundingClientRect(), f=document.querySelector('footer').getBoundingClientRect();
          if (t.bottom>f.top-10) bad.push('chips-hit-footer'); return bad; }""")
        pg.locator("#stage").screenshot(path=str(png))
        b.close()
    Image.open(png).convert("RGB").save(out, quality=92, subsampling=0, optimize=True)
    print(out, "over:", over)


if __name__ == "__main__":
    VIDEO = VIDEOS[sys.argv[2] if len(sys.argv) > 2 else "agi"]
    build(sys.argv[1])
