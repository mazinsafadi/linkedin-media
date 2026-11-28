#!/usr/bin/env python3
"""Build the AI Academy MENA post images (1080x1350) on the Academy's own Facebook photos.
usage: build.py [<post key>|all]"""
import sys, os, random
from PIL import Image, ImageFilter, ImageEnhance
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ICON_DIR = f"{HERE}/node_modules/lucide-static/icons"
REPO_PHOTOS = os.path.normpath(os.path.join(HERE, "..", "..", "academy", "photos"))
LOGO = "src/logo.png" if os.path.isfile(f"{HERE}/src/logo.png") else "logo.png"
W, H = 1080, 1350
CARD = dict(x=64, y=180, w=952, h=660)


def icon(name):
    s = open(f"{ICON_DIR}/{name}.svg", encoding="utf-8").read()
    s = s[s.index("<svg"):]
    return s.replace('width="24"', 'width="100%"').replace('height="24"', 'height="100%"').replace('class="lucide', 'class="lu lucide')


def find_photo(name):
    """A path, or a name looked up in ./src and in the repo's academy/photos (.jpg or .png)."""
    cands = [name, os.path.join(HERE, name)]
    for d in (os.path.join(HERE, "src"), REPO_PHOTOS):
        cands += [os.path.join(d, name + ext) for ext in (".jpg", ".png")]
    for c in cands:
        if os.path.isfile(c):
            return c
    raise FileNotFoundError(f"photo {name!r} not found in ./src or {REPO_PHOTOS}")


def prep_photo(src, out, top):
    """Crop the card window (full width, starting at `top` source px, clamped to fit) and scale it to the card size."""
    im = Image.open(src).convert("RGB")
    win_h = round(im.width * CARD["h"] / CARD["w"])
    if win_h <= im.height:
        top = max(0, min(top, im.height - win_h))
        box = (0, top, im.width, top + win_h)
    else:  # photo is wider than the card: keep the full height and centre the width
        win_w = round(im.height * CARD["w"] / CARD["h"])
        left = (im.width - win_w) // 2
        box = (left, 0, left + win_w, im.height)
    im = im.crop(box).resize((CARD["w"], CARD["h"]), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.08)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=40, threshold=2))
    im.save(out, quality=96, subsampling=0)


# nodes: (icon, x, y, size, colour)  colour: t teal, a amber, w blue-white, m mini
# arcs:  (from node, to node, bend)  negative bend = up for left-to-right, right for top-to-bottom
POSTS = {
    "en": dict(
        dir="ltr", photo="workshop-robotics", top=500, seed=11,
        nodes=[("bot", 68, 215, 96, "t"), ("code-xml", 262, 190, 100, "w"), ("cpu", 850, 190, 92, "t"),
               ("rocket", 1012, 226, 84, "a"), ("puzzle", 996, 904, 92, "a"),
               ("sparkles", 556, 146, 52, "m"), ("cog", 1046, 566, 52, "m"), ("atom", 35, 440, 52, "m"), ("palette", 35, 650, 52, "m")],
        arcs=[(0, 1, -26), (1, 2, -88), (2, 3, -30), (3, 4, -84), (0, 7, 24), (7, 8, 10)],
        kicker="Hands-on AI &amp; STEAM education",
        headline="Tomorrow's innovators<br>are building today.",
        body="""<div class="chips">
  <span class="chip"><i>{ic_blocks}</i>Children &amp; youth</span>
  <span class="chip am"><i>{ic_cap}</i>Professionals</span>
  <span class="chip"><i>{ic_cog}</i>Organizations</span>
</div>
<p class="line">Programming · Robotics · Digital art · Science</p>""",
        foot_a='<span class="site lat">aiaj.xyz</span>',
        foot_b='<span class="where">Based in Jerusalem</span>',
    ),
    "ar": dict(
        dir="rtl", photo="class-what-is-ai", top=340,
        nodes=[("puzzle", 1012, 215, 96, "a"), ("bot", 818, 190, 100, "t"), ("palette", 230, 190, 92, "w"),
               ("flask-conical", 68, 236, 84, "t"), ("rocket", 84, 904, 92, "a"), ("code-xml", 1012, 500, 88, "t"), ("atom", 68, 430, 88, "w"),
               ("sparkles", 524, 146, 52, "m"), ("cog", 35, 690, 52, "m"), ("cpu", 1045, 760, 52, "m")],
        arcs=[(1, 0, -26), (2, 1, -88), (3, 2, -30), (3, 6, 20), (6, 8, 16), (8, 4, 10), (0, 5, -24), (5, 9, -16)],
        kicker="برنامج تفاعلي عملي للمرحلة الابتدائية",
        headline="رحلة علماء المستقبل",
        body="""<div class="stats">
  <div class="stat"><b class="lat">15</b><span>لقاءً</span></div>
  <div class="stat am"><b class="lat">30</b><span>ساعة</span></div>
  <div class="stat"><b class="rng">1–6</b><span>الصفوف</span></div>
</div>
<p class="line">برمجة وروبوتات · فن رقمي · علوم واكتشاف · مهارات حياتية</p>""",
        foot_a='<span class="cta">لحجز ورشة تعريفية <b class="lat">054-878-8550</b></span>',
        foot_b='<span class="site lat">aiaj.xyz</span>',
    ),
    "ar-innovators": dict(
        dir="rtl", lang="ar", photo="workshop-robotics", top=500, seed=11, h1=84,
        nodes=[("bot", 68, 215, 96, "t"), ("code-xml", 262, 190, 100, "w"), ("cpu", 850, 190, 92, "t"),
               ("rocket", 1012, 226, 84, "a"), ("puzzle", 84, 904, 92, "a"),
               ("sparkles", 556, 146, 52, "m"), ("cog", 1046, 566, 52, "m"), ("atom", 35, 440, 52, "m"), ("palette", 35, 650, 52, "m")],
        arcs=[(0, 1, -26), (1, 2, -88), (2, 3, -30), (3, 6, -20), (0, 7, 24), (7, 8, 10), (8, 4, 10)],
        kicker='تعليم عملي في الذكاء الاصطناعي وعلوم <span class="lat">STEAM</span>',
        headline="مبتكرو الغد يبنون اليوم",
        body="""<div class="chips">
  <span class="chip"><i>{ic_blocks}</i>الأطفال والشباب</span>
  <span class="chip am"><i>{ic_cap}</i>المحترفون</span>
  <span class="chip"><i>{ic_cog}</i>المؤسسات</span>
</div>
<p class="line">برمجة · روبوتات · فن رقمي · علوم</p>""",
        foot_a='<span class="cta">للتواصل <b class="lat">054-878-8550</b></span>',
        foot_b='<span class="site lat">aiaj.xyz</span>',
    ),
}

# Facebook version of the program post: same layout, different last line
POSTS["ar-facebook"] = dict(POSTS["ar"], body=POSTS["ar"]["body"].replace(
    '<p class="line">برمجة وروبوتات · فن رقمي · علوم واكتشاف · مهارات حياتية</p>',
    '<p class="line">مسجَّل في منظومة جيفن <span class="he">(גפ"ן)</span> · رقم البرنامج <b class="lat num">71946</b></p>'))

CSS = """
@font-face{font-family:"Plex Arabic";font-weight:400;src:url("node_modules/@fontsource/ibm-plex-sans-arabic/files/ibm-plex-sans-arabic-arabic-400-normal.woff2") format("woff2")}
@font-face{font-family:"Plex Arabic";font-weight:500;src:url("node_modules/@fontsource/ibm-plex-sans-arabic/files/ibm-plex-sans-arabic-arabic-500-normal.woff2") format("woff2")}
@font-face{font-family:"Plex Arabic";font-weight:600;src:url("node_modules/@fontsource/ibm-plex-sans-arabic/files/ibm-plex-sans-arabic-arabic-600-normal.woff2") format("woff2")}
@font-face{font-family:"Plex Arabic";font-weight:700;src:url("node_modules/@fontsource/ibm-plex-sans-arabic/files/ibm-plex-sans-arabic-arabic-700-normal.woff2") format("woff2")}
@font-face{font-family:"Grotesk";font-weight:500;src:url("node_modules/@fontsource/space-grotesk/files/space-grotesk-latin-500-normal.woff2") format("woff2")}
@font-face{font-family:"Grotesk";font-weight:700;src:url("node_modules/@fontsource/space-grotesk/files/space-grotesk-latin-700-normal.woff2") format("woff2")}
@font-face{font-family:"Plex Hebrew";font-weight:500;src:url("node_modules/@fontsource/ibm-plex-sans-hebrew/files/ibm-plex-sans-hebrew-hebrew-500-normal.woff2") format("woff2")}
*{box-sizing:border-box}
html,body{margin:0;background:#0B1530}
#stage{position:relative;width:1080px;height:1350px;overflow:hidden;background:#0B1530;color:#F2F5FA;font-family:"Grotesk","Plex Arabic",sans-serif}
#stage[dir=rtl]{font-family:"Plex Arabic","Grotesk",sans-serif}
.lat{font-family:"Grotesk",sans-serif;direction:ltr;unicode-bidi:isolate}
.rng{font-family:"Grotesk",sans-serif;direction:rtl;unicode-bidi:isolate}
.he{font-family:"Plex Hebrew",sans-serif;direction:rtl;unicode-bidi:isolate}
.bgglow{position:absolute;left:-200px;top:-300px;width:1480px;height:1250px;background:radial-gradient(closest-side,rgba(46,230,197,.12),rgba(46,230,197,0) 70%)}
.motif{position:absolute;inset-inline-start:-190px;bottom:-230px}
header{position:absolute;left:64px;right:64px;top:40px;height:84px;display:flex;align-items:center}
.brand{display:flex;align-items:center;gap:18px}
.logo{width:84px;height:84px;border-radius:22px;background:#000C7C;overflow:hidden;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 2px rgba(46,230,197,.45),0 0 26px rgba(46,230,197,.28)}
.logo img{width:92%;height:auto;display:block}
.names{display:flex;flex-direction:column;gap:3px}
.names .n1{font-family:"Grotesk",sans-serif;font-weight:700;font-size:31px;letter-spacing:.2px;direction:ltr;line-height:1.1}
.names .n2{font-family:"Plex Arabic",sans-serif;font-weight:500;font-size:22px;color:#A9B6D3;direction:rtl;line-height:1.25}
[dir=rtl] .names{align-items:flex-start}
[dir=ltr] .names .n2{text-align:left}
.card{position:absolute;left:64px;top:180px;width:952px;height:660px;border-radius:44px;overflow:hidden;border:2px solid rgba(46,230,197,.7);box-shadow:0 0 0 8px rgba(46,230,197,.08),0 30px 80px rgba(0,0,0,.55),0 0 60px rgba(46,230,197,.22)}
.card img{position:absolute;left:0;top:0;width:952px;height:660px;display:block}
.card .shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,21,48,.30) 0%,rgba(11,21,48,0) 17%,rgba(11,21,48,0) 86%,rgba(11,21,48,.30) 100%)}
.arcs{position:absolute;left:0;top:0;pointer-events:none}
.ic{position:absolute;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;border:2.5px solid rgba(255,255,255,.92);transform:translate(-50%,-50%)}
.ic.t{background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.34),rgba(46,230,197,.36) 46%,rgba(11,21,48,.88) 100%);box-shadow:0 0 0 7px rgba(46,230,197,.20),0 0 38px rgba(46,230,197,.85),inset 0 0 20px rgba(255,255,255,.28)}
.ic.a{background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.36),rgba(255,181,71,.44) 46%,rgba(11,21,48,.88) 100%);box-shadow:0 0 0 7px rgba(255,181,71,.22),0 0 38px rgba(255,181,71,.9),inset 0 0 20px rgba(255,255,255,.28)}
.ic.w{background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.40),rgba(122,167,255,.42) 46%,rgba(11,21,48,.88) 100%);box-shadow:0 0 0 7px rgba(122,167,255,.22),0 0 38px rgba(122,167,255,.9),inset 0 0 20px rgba(255,255,255,.28)}
.ic.m{border:2px solid rgba(255,255,255,.82);background:rgba(11,21,48,.86);box-shadow:0 0 18px rgba(255,255,255,.5)}
.ic span{width:50%;height:50%;display:block;filter:drop-shadow(0 0 7px rgba(255,255,255,.95))}
.ic.m span{width:54%;height:54%;filter:none}
.lu{stroke-width:1.9}
.text{position:absolute;left:64px;right:64px;top:868px;display:flex;flex-direction:column;align-items:flex-start}
.kicker{font-family:"Grotesk",sans-serif;font-weight:700;font-size:24px;letter-spacing:.16em;text-transform:uppercase;color:#2EE6C5}
[dir=rtl] .kicker{font-family:"Plex Arabic",sans-serif;font-weight:600;font-size:30px;letter-spacing:0}
h1{margin:14px 0 0;font-family:"Grotesk",sans-serif;font-weight:700;font-size:70px;line-height:1.07;letter-spacing:-.022em;color:#fff}
[dir=rtl] h1{font-family:"Plex Arabic",sans-serif;font-size:92px;line-height:1.22;letter-spacing:0;margin-top:2px}
.chips{display:flex;gap:16px;margin-top:30px;flex-wrap:nowrap}
.chip{display:flex;align-items:center;gap:12px;padding:13px 24px;padding-inline-start:18px;border-radius:999px;border:2px solid rgba(46,230,197,.7);background:rgba(46,230,197,.10);font-size:27px;font-weight:700;white-space:nowrap}
.chip.am{border-color:rgba(255,181,71,.8);background:rgba(255,181,71,.10)}
.chip i{width:34px;height:34px;display:block;color:#2EE6C5}
.chip.am i{color:#FFB547}
.line{margin:24px 0 0;font-size:27px;font-weight:500;color:#C9D3E6;line-height:1.4}
[dir=rtl] .line{font-size:29px;margin-top:16px}
[dir=rtl] .text{top:860px}
.line .num{color:#2EE6C5;font-weight:700;font-size:32px}
.stats{display:flex;gap:18px;margin-top:20px;width:100%}
.stat{flex:1;display:flex;align-items:baseline;justify-content:center;gap:14px;padding:14px 10px;border-radius:26px;border:2px solid rgba(46,230,197,.65);background:rgba(46,230,197,.09)}
.stat.am{border-color:rgba(255,181,71,.8);background:rgba(255,181,71,.09)}
.stat b{font-size:62px;font-weight:700;line-height:1;color:#2EE6C5}
.stat.am b{color:#FFB547}
.stat span{font-size:30px;font-weight:600;color:#F2F5FA}
footer{position:absolute;left:64px;right:64px;bottom:46px;display:flex;flex-direction:column;gap:20px}
footer .rule{height:1.5px;background:rgba(169,182,211,.28)}
footer .row{display:flex;align-items:center;justify-content:space-between}
.site{font-size:31px;font-weight:700;color:#2EE6C5}
.where{font-size:27px;font-weight:500;color:#A9B6D3}
.cta{display:flex;align-items:center;gap:16px;background:#2EE6C5;color:#0B1530;border-radius:18px;padding:10px 26px;font-size:29px;font-weight:700}
.cta b{font-size:31px}
"""

MOTIF = """<svg class="motif" aria-hidden="true" width="620" height="620" viewBox="0 0 620 620"><g fill="none" stroke="#182A57" stroke-width="2"><circle cx="310" cy="310" r="300"/><circle cx="310" cy="310" r="225"/><circle cx="310" cy="310" r="150"/><path d="M310 10 V160 M310 460 V610 M10 310 H160 M460 310 H610"/><path d="M98 98 L204 204 M522 98 L416 204 M98 522 L204 416 M522 522 L416 416"/></g></svg>"""


def arcs_svg(nodes, arcs, seed):
    out = ['<svg class="arcs" width="1080" height="1350" viewBox="0 0 1080 1350"><defs><filter id="gl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs><g filter="url(#gl)" fill="none" stroke-linecap="round">']
    curves = []
    for a, b, bend in arcs:
        x1, y1 = nodes[a][1], nodes[a][2]
        x2, y2 = nodes[b][1], nodes[b][2]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        L = (dx * dx + dy * dy) ** .5
        cx, cy = mx - dy / L * bend, my + dx / L * bend
        curves.append(((x1, y1), (cx, cy), (x2, y2)))
        out.append(f'<path d="M{x1} {y1} Q{cx:.1f} {cy:.1f} {x2} {y2}" stroke="rgba(255,255,255,.92)" stroke-width="3" stroke-dasharray="1 11"/>')
    out.append('</g><g>')
    r = random.Random(seed)
    for _ in range(30):
        p0, p1, p2 = curves[r.randrange(len(curves))]
        t = r.uniform(.12, .88)
        x = (1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0] + r.uniform(-20, 20)
        y = (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1] + r.uniform(-20, 20)
        if not (6 < x < 1074):
            continue
        s = r.uniform(3.5, 8.5)
        col = r.choice(["#ffffff", "#7FF2DD", "#FFD79A"])
        out.append(f'<path d="M{x:.1f} {y - s:.1f} Q{x:.1f} {y:.1f} {x + s:.1f} {y:.1f} Q{x:.1f} {y:.1f} {x:.1f} {y + s:.1f} Q{x:.1f} {y:.1f} {x - s:.1f} {y:.1f} Q{x:.1f} {y:.1f} {x:.1f} {y - s:.1f}Z" fill="{col}" opacity="{r.uniform(.6, 1):.2f}"/>')
    out.append('</g></svg>')
    return "".join(out)


def page(lang):
    p = POSTS[lang]
    prep_photo(find_photo(p['photo']), f"{HERE}/out/photo_{lang}.jpg", p["top"])
    body = p["body"].format(ic_blocks=icon("blocks"), ic_cap=icon("graduation-cap"), ic_cog=icon("cog"))
    h1s = f' style="font-size:{p["h1"]}px"' if "h1" in p else ""
    nodes = "".join(f'<div class="ic {c}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px"><span>{icon(n)}</span></div>' for n, x, y, s, c in p["nodes"])
    return f"""<!doctype html><html lang="{p.get('lang', lang)}"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="stage" dir="{p['dir']}">
  <div class="bgglow"></div>{MOTIF}
  <header>
    <div class="brand"><div class="logo"><img src="{LOGO}" alt=""></div>
      <div class="names"><span class="n1">AI Academy MENA</span><span class="n2">أكاديمية الذكاء الاصطناعي</span></div></div>
  </header>
  <div class="card"><img src="out/photo_{lang}.jpg" alt=""><div class="shade"></div></div>
  {arcs_svg(p['nodes'], p['arcs'], p.get('seed', 5))}
  {nodes}
  <section class="text">
    <div class="kicker">{p['kicker']}</div>
    <h1{h1s}>{p['headline']}</h1>
    {body}
  </section>
  <footer><div class="rule"></div><div class="row">{p['foot_a']}{p['foot_b']}</div></footer>
</div></body></html>"""


def main():
    os.makedirs(f"{HERE}/out", exist_ok=True)
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    langs = list(POSTS) if which == "all" else [which]
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none", "--disable-lcd-text"])
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for lang in langs:
            path = f"{HERE}/post_{lang}.html"
            open(path, "w", encoding="utf-8").write(page(lang))
            pg.goto(f"file://{path}")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(400)
            png = f"{HERE}/out/academy-{lang}.png"
            pg.screenshot(path=png, type="png")
            Image.open(png).convert("RGB").save(f"{HERE}/out/academy-{lang}.jpg", quality=93, subsampling=0, optimize=True)
            info = pg.evaluate("""() => {
              const R = e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
              const hit = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
              const texts = [...document.querySelectorAll('.names, .kicker, h1, .chips, .stats, .line, footer .row > *')].map(e => [e.className || e.tagName, R(e)]);
              const ics = [...document.querySelectorAll('.ic')].map(R);
              const coll = [];
              for (const [n, t] of texts) for (const c of ics) if (hit(t, c)) coll.push(n + ' x ' + c.join(','));
              const over = texts.filter(([n, t]) => t[2] > 1017 || t[0] < 63).map(([n]) => n);
              const fonts = [...document.fonts].filter(f => f.status === 'loaded').length;
              return {text: R(document.querySelector('.text')), h1: R(document.querySelector('h1')), footer: R(document.querySelector('footer')), names: R(document.querySelector('.names')), coll, over, fonts};
            }""")
            print(lang, info, os.path.getsize(f"{HERE}/out/academy-{lang}.jpg") // 1024, "KB")
        b.close()


main()
