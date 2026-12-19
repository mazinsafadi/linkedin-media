#!/usr/bin/env python3
"""New Facebook post style for the AI Academy page (from 20 Dec 2026): a full-bleed program photo with an
AI-vision layer (detection frames and callouts on kits, sparkles, confetti), then a big headline, a line, a
comment bubble with the post's question, and the standard footer. Arabic only, 1080x1350.

Layouts:
  moment   a real moment (closing day, teamwork): photo, stamp sticker, confetti and sparkles off the heads
  anatomy  what is inside a kit: callouts with leader lines from parts of the kit to glass tags
  quiz     a question with three answers (أ ب ج); the "-answer" variant marks the right one (for the story)

usage: fb2.py KEY [OUT.jpg]      render one post (also KEY-answer for quizzes); prints coll/over/on_faces
       fb2.py plan KEY           photo crop with face boxes and a 100 px grid, to place effects
Faces in academy/photos are already blurred; effects never sit on a head (the script checks every effect
against the face boxes from the photo's JSON)."""
import json, random, sys
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

from yt_card import icon, head_css

HERE = Path(__file__).resolve().parent
PHOTOS = HERE / "../../academy/photos"
W = 1080

POSTS = {
    # Sun 20 Dec 2026: teens with their certificates (first use of this photo)
    "fb2-teens": dict(layout="moment", photo="teens-certificates", focus=[0.5, 0.56], zoom=1.0, ph=860,
        heads=[[13, 408, 77, 472], [43, 448, 107, 512], [123, 428, 187, 492], [166, 426, 230, 490], [273, 418, 337, 482], [326, 404, 390, 468], [430, 400, 494, 464], [573, 430, 637, 494], [693, 418, 757, 482], [790, 403, 854, 467], [790, 460, 854, 524], [918, 298, 982, 362]],  # faces covered by emoji stickers (not in the JSON)
        stamp=dict(text="لحظة فخر", icon="award", x=880, y=200, rot=-8),
        confetti=dict(zones=[[300, 130, 860, 290]], n=40, seed=4),
        sparkles=[(560, 250, 16, "#FFD79A"), (340, 214, 12, "#7FF2DD"), (780, 288, 12, "#ffffff")],
        kicker="من يوم ختامي في الأكاديمية",
        headline='شهادة بيد…<br><mark>ومشروع</mark> في الرأس',
        sub="شباب أنهوا البرنامج وفي جعبة كلٍّ منهم فكرة لمشروعه القادم",
        question="ما الفكرة التي تتمنّى أن يحوّلها ابنك أو ابنتك إلى مشروع؟ اكتبها لنا"),
    # Mon 21 Dec 2026: quiz on the rangefinder robot (the story shows the answer)
    "fb2-quiz-range": dict(layout="quiz", photo="boys-rangefinder-robot", focus=[0.5, 0.64], zoom=1.25, ph=640,
        frame=dict(box=[486, 306, 630, 454], text="روبوت بمستشعر مسافة", icon="radar"),
        sparkles=[(452, 292, 14, "#7FF2DD"), (664, 330, 12, "#FFD79A"), (300, 230, 10, "#ffffff")],
        kicker="سؤال اليوم من المختبر",
        headline="كيف يعرف الروبوت أن أمامه عائقاً؟",
        options=["ينظر بعينين مثل عيوننا", "يرسل صوتاً لا نسمعه ويقيس زمن ارتداده", "يحفظ مكان كل شيء في الغرفة"], answer=1,
        note="مستشعر المسافة يطلق موجات فوق صوتية، وحين ترتدّ بسرعة يعرف الروبوت أن العائق قريب",
        question="اكتبوا حرف الإجابة في التعليقات"),
    # Wed 23 Dec 2026: what is inside a small circuit
    "fb2-inside-kit": dict(layout="anatomy", photo="girls-sound-kit-show", focus=[0.6, 0.64], zoom=2.0, ph=860,
        callouts=[dict(pt=[396, 256], tag=[228, 190], text="المستشعر: يلتقط الصوت", icon="audio-waveform"),
                  dict(pt=[700, 298], tag=[862, 215], text="الأسلاك: طريق الكهرباء", icon="cable", am=True),
                  dict(pt=[650, 432], tag=[880, 520], text="البطاريات: الطاقة", icon="battery-full"),
                  dict(pt=[520, 488], tag=[205, 575], text="القاعدة: نثبّت القطع", icon="layout-grid", am=True)],
        sparkles=[(560, 180, 14, "#FFD79A"), (300, 420, 10, "#7FF2DD"), (820, 400, 11, "#ffffff")],
        kicker="داخل الدارة",
        headline='أربعة أجزاء… <mark>ودارة تعمل</mark>',
        sub="قبل البرمجة يتعرّف الطلاب على كل جزء ودوره",
        question="أيّ جزء تظنّه الأهمّ في الدارة؟ ولماذا؟"),
    # Fri 25 Dec 2026: the group around the robotics table (first use of this photo)
    "fb2-team-table": dict(layout="moment", photo="group-table", focus=[0.5, 0.6], zoom=1.0, ph=860,
        heads=[[98, 358, 162, 422], [48, 413, 112, 477], [113, 428, 177, 492], [231, 393, 295, 457], [411, 364, 475, 428], [446, 388, 510, 452], [498, 396, 562, 460], [540, 373, 604, 437], [608, 368, 672, 432], [690, 388, 754, 452], [738, 376, 802, 440], [793, 373, 857, 437], [916, 366, 980, 430]],  # faces covered by emoji stickers (not in the JSON)
        stamp=dict(text="فريق واحد", icon="users", x=905, y=178, rot=-8),
        confetti=dict(zones=[[0, 120, 1080, 300]], n=30, seed=9),
        frame=dict(box=[295, 486, 648, 564], text="مشروع الفريق", icon="blocks"),
        sparkles=[(620, 250, 14, "#FFD79A"), (420, 230, 12, "#7FF2DD")],
        kicker="حول طاولة واحدة",
        headline='كلّ يد تضيف <mark>قطعة</mark>',
        sub="نبني معاً، نجرّب معاً، ونفرح بالنتيجة معاً",
        question="لو كان لك مقعد على هذه الطاولة، ماذا ستبني أولاً؟"),
}


def crop_photo(name, w, h, focus, zoom):
    src = Image.open(PHOTOS / f"{name}.jpg").convert("RGB")
    meta = json.load(open(PHOTOS / f"{name}.json"))
    iw, ih = src.size
    s = max(w / iw, h / ih) * zoom
    cw, ch = w / s, h / s
    x0 = min(max(focus[0] * iw - cw / 2, 0), iw - cw)
    y0 = min(max(focus[1] * ih - ch / 2, 0), ih - ch)
    im = src.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch))).resize((w, h), Image.LANCZOS)
    faces = []
    for f in meta.get("faces", []) + meta.get("faces_manual", []):
        fx0, fy0, fx1, fy1 = ((f[0] * iw - x0) * s, (f[1] * ih - y0) * s, (f[2] * iw - x0) * s, (f[3] * ih - y0) * s)
        if fx1 > 0 and fy1 > 0 and fx0 < w and fy0 < h:
            faces.append([round(fx0), round(fy0), round(fx1), round(fy1)])
    return im, faces


def sparkle(x, y, s, c):
    return (f'<path class="fx" d="M{x} {y - s} Q{x} {y} {x + s} {y} Q{x} {y} {x} {y + s} Q{x} {y} {x - s} {y} Q{x} {y} {x} {y - s}Z" '
            f'fill="{c}" opacity=".95" filter="url(#gl)"/>')


CSS = """
.ph{position:absolute;left:0;top:0;width:1080px;overflow:hidden}
.ph img{display:block;width:1080px}
.ph .shade-top{position:absolute;left:0;right:0;top:0;height:250px;background:linear-gradient(180deg,rgba(11,21,48,.92),rgba(11,21,48,0))}
.ph .shade-bot{position:absolute;left:0;right:0;bottom:0;height:300px;background:linear-gradient(180deg,rgba(11,21,48,0),rgba(11,21,48,.86) 70%,#0B1530)}
.ph svg.fxl{position:absolute;left:0;top:0}
.ph .grid{position:absolute;left:0;right:0;bottom:0;height:300px;background-image:linear-gradient(rgba(46,230,197,.10) 1.5px,transparent 1.5px),linear-gradient(90deg,rgba(46,230,197,.10) 1.5px,transparent 1.5px);background-size:46px 46px;
  -webkit-mask-image:linear-gradient(180deg,transparent,#000 60%,transparent)}
.ctag{position:absolute;transform:translate(-50%,-50%);display:flex;align-items:center;gap:10px;padding:8px 18px 8px 14px;border-radius:14px;background:rgba(6,14,32,.82);
  border:2px solid rgba(46,230,197,.95);color:#fff;font-size:28px;font-weight:700;white-space:nowrap;box-shadow:0 0 22px rgba(46,230,197,.5)}
.ctag i{width:30px;height:30px;display:block;color:#2EE6C5}
.ctag.am{border-color:rgba(255,181,71,.95);box-shadow:0 0 22px rgba(255,181,71,.5)}
.ctag.am i{color:#FFB547}
.stamp{position:absolute;transform:translate(-50%,-50%) rotate(var(--r));display:flex;align-items:center;gap:12px;padding:14px 26px;border-radius:20px;background:#FFB547;color:#0B1530;
  font-size:36px;font-weight:700;white-space:nowrap;box-shadow:0 10px 30px rgba(0,0,0,.45),0 0 0 6px rgba(255,181,71,.25)}
.stamp i{width:40px;height:40px;display:block}
.body{position:absolute;left:64px;right:64px;display:flex;flex-direction:column;align-items:flex-start}
.body .kicker{font-size:32px}
.body h1{font-size:84px;line-height:1.2;margin-top:4px}
.body h1 mark{background:none;color:#fff;position:relative;padding:0 6px}
.body h1 mark::after{content:"";position:absolute;left:0;right:0;bottom:10px;height:22px;background:#2EE6C5;opacity:.55;z-index:-1;border-radius:6px}
.body h1 mark{z-index:0}
.sub{margin-top:8px;font-size:36px;font-weight:500;color:#C9D3E6;line-height:1.4}
.bubble{position:absolute;left:64px;right:64px;display:flex;align-items:center;gap:20px;padding:20px 28px;border-radius:26px;background:rgba(255,181,71,.12);border:2.5px solid rgba(255,181,71,.9);
  font-size:32px;font-weight:600;line-height:1.4;color:#fff}
.bubble::after{content:"";position:absolute;bottom:-17px;inset-inline-start:70px;width:28px;height:28px;background:#1d2638;border-right:2.5px solid rgba(255,181,71,.9);border-bottom:2.5px solid rgba(255,181,71,.9);transform:rotate(45deg)}
.bubble i{flex:none;width:52px;height:52px;display:block;color:#FFB547}
.opts{position:absolute;left:64px;right:64px;display:flex;flex-direction:column;gap:16px}
.opt{display:flex;align-items:center;gap:20px;padding:14px 22px;border-radius:22px;background:rgba(169,182,211,.10);border:2px solid rgba(169,182,211,.35);font-size:33px;font-weight:600;color:#F2F5FA;line-height:1.3}
.opt b{flex:none;width:58px;height:58px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#16244A;border:2px solid rgba(46,230,197,.8);color:#2EE6C5;font-size:32px}
.opt.ok{background:rgba(46,230,197,.16);border-color:#2EE6C5;box-shadow:0 0 26px rgba(46,230,197,.35)}
.opt.ok b{background:#2EE6C5;color:#0B1530}
.opt.dim{opacity:.45}
.opt .chk{margin-inline-start:auto;width:44px;height:44px;color:#2EE6C5;display:block;flex:none}
.note{position:absolute;left:64px;right:64px;font-size:30px;font-weight:500;color:#C9D3E6;line-height:1.45}
.face{position:absolute;pointer-events:none}
"""


def page(key, answer=False):
    P = POSTS[key]
    ph = P.get("ph", 860)
    im, faces = crop_photo(P["photo"], W, ph, P["focus"], P.get("zoom", 1.0))
    faces = faces + P.get("heads", [])
    img = HERE / f"out/fb2_{key}_photo.jpg"
    im.save(img, quality=93)
    svg = ['<defs><filter id="gl" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>']
    html = []
    # confetti in the given zones, never on a head
    if "confetti" in P:
        c = P["confetti"]; rnd = random.Random(c["seed"]); cols = ["#2EE6C5", "#FFB547", "#FF6FAE", "#7FF2DD", "#ffffff"]
        n = 0
        while n < c["n"]:
            z = rnd.choice(c["zones"]); x = rnd.uniform(z[0] + 20, z[2] - 20); y = rnd.uniform(z[1], z[3])
            w, h, r = rnd.uniform(10, 20), rnd.uniform(6, 11), rnd.uniform(0, 180)
            if any(f[0] - 30 < x < f[2] + 30 and f[1] - 30 < y < f[3] + 30 for f in faces):
                continue
            svg.append(f'<rect class="fx" x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="{rnd.choice(cols)}" opacity=".9" transform="rotate({r:.0f} {x:.1f} {y:.1f})"/>')
            n += 1
    for x, y, s, col in P.get("sparkles", []):
        svg.append(sparkle(x, y, s, col))
    # detection frame on a kit (never on a person)
    if "frame" in P:
        x0, y0, x1, y1 = P["frame"]["box"]; L = 34
        for (cx, cy, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            svg.append(f'<path class="fx" d="M{cx} {cy + dy * L} L{cx} {cy} L{cx + dx * L} {cy}" stroke="#2EE6C5" stroke-width="6" fill="none" stroke-linecap="round" filter="url(#gl)"/>')
        svg.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="#2EE6C5" opacity=".07"/>')
        html.append(f'<div class="ctag fx" style="left:{(x0 + x1) / 2}px;top:{y1 + 34}px"><i>{icon(P["frame"]["icon"])}</i>{P["frame"]["text"]}</div>')
    # callouts: a dot on the part, a leader line, a glass tag
    for c in P.get("callouts", []):
        (px, py), (tx, ty) = c["pt"], c["tag"]
        col = "#FFB547" if c.get("am") else "#2EE6C5"
        svg.append(f'<line class="fx" x1="{px}" y1="{py}" x2="{tx}" y2="{ty}" stroke="{col}" stroke-width="3" stroke-dasharray="2 0" opacity=".95"/>'
                   f'<circle class="fx" cx="{px}" cy="{py}" r="22" fill="none" stroke="{col}" stroke-width="3" opacity=".6"/>'
                   f'<circle class="fx" cx="{px}" cy="{py}" r="9" fill="{col}" filter="url(#gl)"/>')
        html.append(f'<div class="ctag fx{" am" if c.get("am") else ""}" style="left:{tx}px;top:{ty}px"><i>{icon(c["icon"])}</i>{c["text"]}</div>')
    if "stamp" in P:
        s = P["stamp"]
        html.append(f'<div class="stamp fx" style="left:{s["x"]}px;top:{s["y"]}px;--r:{s["rot"]}deg"><i>{icon(s["icon"])}</i>{s["text"]}</div>')
    facediv = "".join(f'<div class="face" data-f="1" style="left:{f[0]}px;top:{f[1]}px;width:{f[2] - f[0]}px;height:{f[3] - f[1]}px"></div>' for f in faces)
    photo = (f'<div class="ph" style="height:{ph}px"><img src="out/{img.name}" style="height:{ph}px"><div class="shade-top"></div><div class="grid"></div><div class="shade-bot"></div>'
             f'<svg class="fxl" width="{W}" height="{ph}" viewBox="0 0 {W} {ph}">{"".join(svg)}</svg>{"".join(html)}{facediv}</div>')
    if P["layout"] == "quiz":
        top = ph - 70
        opts = "".join(
            f'<div class="opt{(" ok" if answer and i == P["answer"] else " dim" if answer else "")}"><b>{"أبج"[i]}</b><span>{t}</span>'
            + (f'<i class="chk">{icon("circle-check")}</i>' if answer and i == P["answer"] else "") + "</div>"
            for i, t in enumerate(P["options"]))
        body = (f'<section class="body" style="top:{top}px"><div class="kicker">{P["kicker"] if not answer else "الإجابة الصحيحة"}</div>'
                f'<h1 style="font-size:64px">{P["headline"]}</h1></section>'
                f'<div class="opts" style="top:{top + 196}px">{opts}</div>')
        if answer:
            body += f'<div class="note" style="top:{top + 196 + 3 * 104 + 18}px">{P["note"]}</div>'
        else:
            body += (f'<div class="bubble" style="top:{top + 196 + 3 * 104 + 22}px;padding:14px 26px"><i>{icon("message-circle")}</i><span>{P["question"]}</span></div>')
    else:
        top = ph - 150
        body = (f'<section class="body" style="top:{top}px"><div class="kicker">{P["kicker"]}</div><h1>{P["headline"]}</h1>'
                f'<div class="sub">{P["sub"]}</div></section>'
                f'<div class="bubble" id="bub"><i>{icon("message-circle")}</i><span>{P["question"]}</span></div>')
    html_doc = (head_css() + CSS + "</style></head><body>\n<div id=\"stage\" dir=\"rtl\">\n" + photo +
                '  <header><div class="brand"><div class="logo"><img src="logo.png" alt=""></div>'
                '<div class="names"><span class="n1">AI Academy MENA</span><span class="n2">أكاديمية الذكاء الاصطناعي</span></div></div></header>\n'
                + body +
                '  <footer><div class="rule"></div><div class="row"><span class="cta">للتواصل <b class="lat">054-878-8550</b></span><span class="site lat">aiaj.xyz</span></div></footer>\n'
                "</div></body></html>")
    out = HERE / f"fb2_{key}{'-answer' if answer else ''}.html"
    out.write_text(html_doc, encoding="utf-8")
    return out


CHECK = """() => {
  const S = document.querySelector('#stage').getBoundingClientRect(), R = e => e.getBoundingClientRect();
  const hit = (a, b, p = 0) => a.left < b.right + p && a.right > b.left - p && a.top < b.bottom + p && a.bottom > b.top - p;
  const faces = [...document.querySelectorAll('.face')].map(R), on_faces = [], over = [], coll = [];
  document.querySelectorAll('.fx').forEach(e => { const r = R(e); if (faces.some(f => hit(r, f, 6))) on_faces.push(e.className.baseVal || e.className || e.tagName); });
  document.querySelectorAll('.body h1,.body .sub,.body .kicker,.bubble,.opt,.note,.ctag,.stamp').forEach(e => { const r = R(e);
    if (r.left < S.left + 40 || r.right > S.right - 40) over.push((e.className || e.tagName) + ':' + Math.round(r.left) + '-' + Math.round(r.right)); });
  const f = R(document.querySelector('footer')), lastEl = [...document.querySelectorAll('.bubble,.note,.opts')].map(R);
  lastEl.forEach(r => { if (r.bottom > f.top - 12) coll.push('hits-footer:' + Math.round(r.bottom) + '>' + Math.round(f.top)); });
  const b = document.querySelector('#bub'), body = document.querySelector('.body');
  return {on_faces, over, coll, body_bottom: Math.round(R(body).bottom), footer_top: Math.round(f.top), bubble: b ? Math.round(R(b).top) : null};
}"""


def render(key, out=None, answer=False):
    pg_path = page(key, answer)
    out = Path(out) if out else HERE / f"out/academy-{key}{'-answer' if answer else ''}.jpg"
    png = HERE / "out/fb2.png"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto(f"file://{pg_path}")
        pg.wait_for_timeout(500)
        # place the comment bubble under the text block
        pg.evaluate("""() => { const b = document.querySelector('#bub'); if (!b) return; const body = document.querySelector('.body').getBoundingClientRect();
                         b.style.top = (body.bottom + 30) + 'px';
                         // move the text block and the bubble down into free space above the footer (at most 120 px)
                         const f = document.querySelector('footer').getBoundingClientRect(), bb = b.getBoundingClientRect();
                         const d = Math.round(Math.min(120, Math.max(0, f.top - 52 - bb.bottom)));
                         const el = document.querySelector('.body'); el.style.top = (parseFloat(el.style.top) + d) + 'px'; b.style.top = (body.bottom + 30 + d) + 'px'; }""")
        res = pg.evaluate(CHECK)
        pg.locator("#stage").screenshot(path=str(png))
        b.close()
    Image.open(png).convert("RGB").save(out, quality=92, subsampling=0, optimize=True)
    print(out.name, "on_faces:", res["on_faces"], "over:", res["over"], "coll:", res["coll"], "| body", res["body_bottom"], "bubble", res["bubble"], "footer", res["footer_top"])
    return out


def plan(key):
    P = POSTS[key]
    im, faces = crop_photo(P["photo"], W, P.get("ph", 860), P["focus"], P.get("zoom", 1.0))
    faces = faces + P.get("heads", [])
    d = ImageDraw.Draw(im)
    for x in range(0, W, 100):
        d.line([(x, 0), (x, im.height)], fill=(46, 230, 197), width=1); d.text((x + 4, 4), str(x), fill=(255, 255, 0))
    for y in range(0, im.height, 100):
        d.line([(0, y), (W, y)], fill=(46, 230, 197), width=1); d.text((4, y + 4), str(y), fill=(255, 255, 0))
    for f in faces:
        d.rectangle(f, outline=(255, 0, 0), width=5)
    out = Path(f"/tmp/fb2_plan_{key}.jpg"); im.save(out, quality=85); print(out, "faces:", faces)


if __name__ == "__main__":
    if sys.argv[1] == "plan":
        plan(sys.argv[2])
    else:
        k = sys.argv[1]
        render(k, sys.argv[2] if len(sys.argv) > 2 else None)
        if POSTS[k]["layout"] == "quiz":
            render(k, None, answer=True)
