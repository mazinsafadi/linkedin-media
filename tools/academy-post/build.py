#!/usr/bin/env python3
"""Build the AI Academy MENA post images (1080x1350) on the Academy's own program photos.
usage: build.py [<post key>|all]

Every photo comes from academy/photos/ with its faces already blurred (blur_faces.py). A post's
optional "fx" adds the AI layer on the photo: detection frames on kits and robots, hologram
projections, floating glass panels, a neural-network overlay and sparkles. Nothing may sit on a
face: the script prints any badge or effect that touches a blurred head ("on_faces"), which must
come back empty."""
import sys, os, json, math, random
import numpy as np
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


def photo_meta(path):
    j = os.path.splitext(path)[0] + ".json"
    return json.load(open(j, encoding="utf-8")) if os.path.isfile(j) else {}


def grade(im):
    """AI-lab colour grade: teal shadows, warm highlights, soft vignette."""
    a = np.asarray(im).astype(np.float32) / 255.0
    lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])[..., None]
    sh, hl = (1 - lum) ** 2, lum ** 2
    a = a + sh * np.array([-0.025, 0.01, 0.04]) + hl * np.array([0.02, 0.008, -0.02])
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / math.sqrt(2)
    a = a * (1 - 0.16 * np.clip(d - 0.4, 0, 1)[..., None] ** 1.4)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def prep_photo(src, out, top, do_grade=False, zoom=1.0, cx=0.5):
    """Crop the card window (photo width / zoom, centred on cx, starting at `top` source px, clamped to fit)
    and scale it to the card size. Returns the transform used, so effects given in photo fractions can be
    placed on the card."""
    im = Image.open(src).convert("RGB")
    win_h = round(im.width * CARD["h"] / CARD["w"])
    if zoom > 1:
        win_w = round(im.width / zoom)
        win_h = round(win_w * CARD["h"] / CARD["w"])
        left = max(0, min(round(cx * im.width - win_w / 2), im.width - win_w))
        top = max(0, min(top, im.height - win_h))
        box = (left, top, left + win_w, top + win_h)
    elif win_h <= im.height:
        top = max(0, min(top, im.height - win_h))
        box = (0, top, im.width, top + win_h)
    else:  # photo is wider than the card: keep the full height and centre the width
        win_w = round(im.height * CARD["w"] / CARD["h"])
        left = (im.width - win_w) // 2
        box = (left, 0, left + win_w, im.height)
    W0, H0 = im.size
    im = im.crop(box).resize((CARD["w"], CARD["h"]), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.08)
    im = ImageEnhance.Contrast(im).enhance(1.04)
    if do_grade:
        im = grade(im)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=40, threshold=2))
    im.save(out, quality=96, subsampling=0)
    return dict(box=box, s=CARD["w"] / (box[2] - box[0]), W=W0, H=H0)


def to_card(T, b):
    """Photo-fraction box [x0, y0, x1, y1] -> card px box."""
    x0, y0 = T["box"][0], T["box"][1]
    return [(b[0] * T["W"] - x0) * T["s"], (b[1] * T["H"] - y0) * T["s"],
            (b[2] * T["W"] - x0) * T["s"], (b[3] * T["H"] - y0) * T["s"]]


def head_boxes(T, meta):
    """Card-px boxes of every blurred head (the blur covers forehead, ears and chin as well)."""
    out = []
    for f in meta.get("faces", []):
        w, h = f[2] - f[0], f[3] - f[1]
        b = to_card(T, [f[0] - 0.28 * w, f[1] - 0.38 * h, f[2] + 0.28 * w, f[3] + 0.22 * h])
        if b[2] > 0 and b[3] > 0 and b[0] < CARD["w"] and b[1] < CARD["h"]:
            out.append([round(v, 1) for v in b])
    return out


def _hits(pt, heads, pad=6):
    return any(h[0] - pad <= pt[0] <= h[2] + pad and h[1] - pad <= pt[1] <= h[3] + pad for h in heads)


def _spark(x, y, s, col, op):
    return (f'<path d="M{x:.1f} {y - s:.1f} Q{x:.1f} {y:.1f} {x + s:.1f} {y:.1f} Q{x:.1f} {y:.1f} {x:.1f} {y + s:.1f} '
            f'Q{x:.1f} {y:.1f} {x - s:.1f} {y:.1f} Q{x:.1f} {y:.1f} {x:.1f} {y - s:.1f}Z" fill="{col}" opacity="{op:.2f}"/>')


PANEL_BODY = {
    "code": lambda: ('<div class="ph">{i}<span class="lat">code</span></div><div class="blk y">when ▶ clicked</div>'
                     '<div class="blk t">motor on · 2 s</div><div class="blk b">light → on</div>').format(i=icon("code-xml")),
    "ai": lambda: ('<div class="ph">{i}<span class="lat">AI</span></div><div class="bars">' +
                   "".join(f'<i style="height:{h}%"></i>' for h in (35, 70, 50, 90, 60, 80, 45, 75)) + '</div>').format(i=icon("brain-circuit")),
    "wave": lambda: ('<div class="ph">{i}<span class="lat">sound</span></div><div class="bars wv">' +
                     "".join(f'<i style="height:{h}%"></i>' for h in (20, 45, 80, 55, 95, 60, 35, 70, 40, 85, 50, 25)) + '</div>').format(i=icon("audio-waveform")),
    "chart": lambda: ('<div class="ph">{i}<span class="lat">progress</span></div><svg class="spark" viewBox="0 0 160 56">'
                      '<polyline points="4,48 30,40 56,42 82,26 108,30 134,14 156,8" fill="none" stroke="#2EE6C5" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
                      '<circle cx="156" cy="8" r="6" fill="#FFB547"/></svg>').format(i=icon("trending-up")),
    # professional code (for the professional-training posts): real-looking lines, not kids' blocks
    "dev": lambda: ('<div class="ph">{i}<span class="lat">code</span></div>'
                    '<div class="dl"><b>reply</b> = ai.chat(prompt)</div><div class="dl"><b>model</b>.fit(X, y)</div>'
                    '<div class="dl"><i>git push</i> origin main</div>').format(i=icon("code-xml")),
    "sensor": lambda: ('<div class="ph">{i}<span class="lat">sensor</span></div><svg class="spark" viewBox="0 0 160 70">'
                       '<path d="M20 64 A60 60 0 0 1 140 64" fill="none" stroke="rgba(255,255,255,.25)" stroke-width="10" stroke-linecap="round"/>'
                       '<path d="M20 64 A60 60 0 0 1 118 22" fill="none" stroke="#2EE6C5" stroke-width="10" stroke-linecap="round"/>'
                       '<line x1="80" y1="64" x2="112" y2="30" stroke="#FFB547" stroke-width="5" stroke-linecap="round"/><circle cx="80" cy="64" r="7" fill="#FFB547"/></svg>').format(i=icon("gauge")),
}


PANEL_BODY_AR = {
    "code": lambda: ('<div class="ph">{i}<span>برمجة</span></div><div class="blk y">عند النقر ▶</div>'
                     '<div class="blk t">شغّل المحرك · 2 ث</div><div class="blk b">أضئ المصباح</div>').format(i=icon("code-xml")),
    "ai": lambda: PANEL_BODY["ai"]().replace('<span class="lat">AI</span>', '<span>ذكاء اصطناعي</span>'),
    "wave": lambda: PANEL_BODY["wave"]().replace('<span class="lat">sound</span>', '<span>صوت</span>'),
    "chart": lambda: PANEL_BODY["chart"]().replace('<span class="lat">progress</span>', '<span>تقدّم</span>').replace('<svg', '<svg style="transform:scaleX(-1)"', 1),
    "sensor": lambda: PANEL_BODY["sensor"]().replace('<span class="lat">sensor</span>', '<span>مستشعر</span>'),
}


def fx_html(fx, T, meta, lang):
    """The AI layer, in card px. Returns (html, heads)."""
    heads = head_boxes(T, meta)
    objs = meta.get("objects", [])
    rtl = lang.startswith("ar")
    svg, html = [], []
    r = random.Random(fx.get("seed", 3))
    cw, ch = CARD["w"], CARD["h"]

    # neural-network constellation in a background zone
    if fx.get("net"):
        z = to_card(T, fx["net"]["zone"])
        z = [max(0, z[0]), max(0, z[1]), min(cw, z[2]), min(ch, z[3])]
        pts, tries = [], 0
        while len(pts) < fx["net"].get("n", 16) and tries < 2000:
            tries += 1
            p = (r.uniform(z[0] + 10, z[2] - 10), r.uniform(z[1] + 10, z[3] - 10))
            if not _hits(p, heads, 18) and all(math.dist(p, q) > 46 for q in pts):
                pts.append(p)
        g = ['<g class="fx-item" data-n="net">']
        done = set()
        for i, p in enumerate(pts):
            near = sorted(range(len(pts)), key=lambda j: math.dist(p, pts[j]))[1:3]
            for j in near:
                if (j, i) in done:
                    continue
                done.add((i, j))
                q = pts[j]
                mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                if not _hits(mid, heads, 10):
                    g.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="rgba(127,242,221,.62)" stroke-width="1.6"/>')
        for p in pts:
            rad = r.choice([3.2, 4, 5.2])
            col = r.choice(["#ffffff", "#7FF2DD", "#7FF2DD", "#FFD79A"])
            g.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{rad}" fill="{col}"/>')
        g.append('</g>')
        svg += g

    # detection frames with labels
    for k, f in enumerate(fx.get("frames", [])):
        o = dict(objs[f] if isinstance(f, int) else f)
        if isinstance(f, dict) and "obj" in f:
            o = dict(objs[f["obj"]], **{k2: v for k2, v in f.items() if k2 != "obj"})
        b = to_card(T, o["box"])
        b = [max(4, b[0]), max(4, b[1]), min(cw - 4, b[2]), min(ch - 4, b[3])]
        w, h = b[2] - b[0], b[3] - b[1]
        L = max(14, min(42, min(w, h) * 0.24))
        col = "#FFB547" if o.get("color") == "a" else "#2EE6C5"
        x0, y0, x1, y1 = b
        d = (f"M{x0} {y0 + L} V{y0} H{x0 + L} M{x1 - L} {y0} H{x1} V{y0 + L} "
             f"M{x1} {y1 - L} V{y1} H{x1 - L} M{x0 + L} {y1} H{x0} V{y1 - L}")
        svg.append(f'<g class="fx-item" data-n="frame{k}"><rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="6" fill="{col}" fill-opacity=".07" '
                   f'stroke="{col}" stroke-opacity=".55" stroke-width="1.4" stroke-dasharray="5 7"/>'
                   f'<path d="{d}" fill="none" stroke="{col}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/></g>')
        text = o["ar"] if rtl else o["en"]
        pos = o.get("pos", "top")
        style = f"left:{x0:.0f}px;" if not rtl else f"right:{cw - x1:.0f}px;"
        style += f"bottom:{ch - y0 + 10:.0f}px;" if pos == "top" else f"top:{y1 + 10:.0f}px;"
        if o.get("chip_at"):
            style = f"left:{o['chip_at'][0]}px;top:{o['chip_at'][1]}px;"
        html.append(f'<div class="fx-item chip-ai{" am" if o.get("color") == "a" else ""}" data-n="label{k}" style="{style}">'
                    f'<i>{icon(o.get("icon", "scan-eye"))}</i><span>{text}</span><b class="dot"></b></div>')

    # hologram projections rising from an object
    for k, hgm in enumerate(fx.get("holo", [])):
        if "card" in hgm:
            cx, top = hgm["card"]
        elif "obj" in hgm:
            b = to_card(T, objs[hgm["obj"]]["box"])
            cx, top = (b[0] + b[2]) / 2 + hgm.get("dx", 0), b[1] + hgm.get("dy", 0)
        else:
            cb = to_card(T, [hgm["at"][0], hgm["at"][1], hgm["at"][0], hgm["at"][1]])
            cx, top = cb[0], cb[1]
        hh, R = hgm.get("h", 120), hgm.get("r", 34)
        col = "255,181,71" if hgm.get("color") == "a" else "46,230,197"
        svg.append(f'<g class="fx-item" data-n="holo{k}"><defs><linearGradient id="hg{k}" x1="0" y1="1" x2="0" y2="0">'
                   f'<stop offset="0" stop-color="rgba({col},.55)"/><stop offset="1" stop-color="rgba({col},0)"/></linearGradient></defs>'
                   f'<polygon points="{cx - 10},{top} {cx + 10},{top} {cx + R * 1.5},{top - hh + R} {cx - R * 1.5},{top - hh + R}" fill="url(#hg{k})"/>'
                   + "".join(f'<line x1="{cx - 10 - (R * 1.5 - 10) * t:.1f}" y1="{top - (hh - R) * t:.1f}" x2="{cx + 10 + (R * 1.5 - 10) * t:.1f}" y2="{top - (hh - R) * t:.1f}" stroke="rgba({col},.45)" stroke-width="1.2"/>'
                             for t in (0.25, 0.5, 0.75)) + '</g>')
        html.append(f'<div class="fx-item holo{" am" if hgm.get("color") == "a" else ""}" data-n="holoicon{k}" '
                    f'style="left:{cx - R:.0f}px;top:{top - hh - R:.0f}px;width:{2 * R}px;height:{2 * R}px"><span>{icon(hgm.get("icon", "lightbulb"))}</span></div>')

    # floating glass panels
    for k, pnl in enumerate(fx.get("panels", [])):
        if "card" in pnl:
            cx, cy = pnl["card"]
        else:
            cb = to_card(T, [pnl["at"][0], pnl["at"][1], pnl["at"][0], pnl["at"][1]])
            cx, cy = cb[0], cb[1]
        pw = pnl.get("w", 190)
        body = (PANEL_BODY_AR if rtl else PANEL_BODY)[pnl["type"]]()
        html.append(f'<div class="fx-item panel{" ar" if rtl else ""}" data-n="panel{k}" style="left:{cx - pw / 2:.0f}px;top:{cy:.0f}px;width:{pw}px;'
                    f'transform:translateY(-50%) rotate({pnl.get("tilt", 0)}deg)">{body}</div>')

    # sparkles anywhere off the heads
    sp = fx.get("sparkles", 0)
    if sp:
        g, n, tries = ['<g class="fx-item" data-n="sparkles">'], 0, 0
        while n < sp and tries < 3000:
            tries += 1
            p = (r.uniform(14, cw - 14), r.uniform(14, ch - 14))
            if _hits(p, heads, 14):
                continue
            g.append(_spark(p[0], p[1], r.uniform(3.5, 8.5), r.choice(["#ffffff", "#7FF2DD", "#FFD79A"]), r.uniform(.55, 1)))
            n += 1
        g.append('</g>')
        svg += g

    scan = ""
    if fx.get("scan") is not None:
        scan = f'<div class="scan" style="top:{fx["scan"] * ch:.0f}px"></div>'
    layer = (f'<svg class="fx" width="{cw}" height="{ch}" viewBox="0 0 {cw} {ch}"><defs><filter id="fxg" x="-20%" y="-20%" width="140%" height="140%">'
             f'<feGaussianBlur stdDeviation="2.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
             f'<g filter="url(#fxg)">{"".join(svg)}</g></svg>{scan}{"".join(html)}')
    return layer, heads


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

# Posts built on the program photos of 2 Dec 2026, with the AI layer ("fx") on the photo
POSTS["en-labs"] = dict(
    dir="ltr", photo="lab-wide-electronics", top=110, zoom=1.3, cx=0.47, seed=11,
    nodes=[("bot", 68, 215, 96, "t"), ("cpu", 850, 190, 92, "t"), ("rocket", 1012, 226, 84, "a"), ("puzzle", 996, 904, 92, "a"),
           ("sparkles", 556, 146, 52, "m"), ("cog", 1046, 566, 52, "m"), ("atom", 35, 440, 52, "m")],
    arcs=[(0, 4, -40), (4, 1, -40), (1, 2, -30), (2, 3, -84), (0, 6, 24)],
    fx=dict(seed=7, sparkles=18,
            net=dict(zone=[0.30, 0.095, 0.62, 0.235], n=12),
            frames=[dict(obj=0, pos="bottom")],
            holo=[dict(card=[80, 292], icon="cpu", h=96, r=28), dict(card=[895, 262], icon="lightbulb", h=88, r=28, color="a")],
            panels=[dict(card=[150, 100], type="code", w=180, tilt=-4), dict(card=[858, 548], type="ai", w=150, tilt=3)]),
    kicker="Inside our school programs",
    headline="Students build real<br>circuits and robots.",
    body="""<div class="chips">
  <span class="chip"><i>{ic_zap}</i>Electronics</span>
  <span class="chip am"><i>{ic_bot}</i>Robotics</span>
  <span class="chip"><i>{ic_code}</i>Coding</span>
</div>
<p class="line">Electronics kits · LEGO robots · Sensors</p>""",
    foot_a='<span class="site lat">aiaj.xyz</span>',
    foot_b='<span class="where">Based in Jerusalem</span>',
)
POSTS["ar-labs"] = dict(
    dir="rtl", lang="ar", photo="lab-wide-lego", top=370, seed=5, h1=84,
    nodes=[("puzzle", 1012, 215, 96, "a"), ("bot", 818, 190, 100, "t"), ("flask-conical", 68, 236, 84, "t"), ("rocket", 84, 904, 92, "a"),
           ("code-xml", 1012, 470, 88, "t"), ("sparkles", 524, 146, 52, "m"), ("cog", 35, 720, 52, "m"), ("cpu", 1045, 760, 52, "m")],
    arcs=[(1, 0, -26), (5, 1, -40), (2, 5, -60), (2, 6, 20), (6, 3, 10), (0, 4, -24), (4, 7, -16)],
    fx=dict(seed=4, sparkles=16,
            net=dict(zone=[0.525, 0.235, 0.815, 0.30], n=9),
            frames=[dict(obj=0, pos="bottom"), dict(obj=1, pos="bottom")],
            holo=[dict(obj=0, icon="bot", h=128, r=32)],
            panels=[dict(card=[250, 72], type="code", w=176, tilt=-3), dict(card=[722, 160], type="chart", w=150, tilt=4)]),
    kicker="من داخل برامجنا في المدارس",
    headline="روبوتات ودارات حقيقية",
    body="""<div class="chips">
  <span class="chip"><i>{ic_zap}</i>إلكترونيات</span>
  <span class="chip am"><i>{ic_bot}</i>روبوتات</span>
  <span class="chip"><i>{ic_code}</i>برمجة</span>
</div>
<p class="line">حقائب إلكترونيات · روبوتات ليغو · مستشعرات</p>""",
    foot_a='<span class="cta">للتواصل <b class="lat">054-878-8550</b></span>',
    foot_b='<span class="site lat">aiaj.xyz</span>',
)

# Arabic copy of the en-labs image for the Academy's Facebook page (same photo and AI layer)
POSTS["ar-labs-electronics"] = dict(POSTS["en-labs"], dir="rtl", lang="ar", h1=84,
    nodes=POSTS["ar-labs"]["nodes"], arcs=POSTS["ar-labs"]["arcs"], seed=POSTS["ar-labs"]["seed"],
    kicker="من داخل برامجنا في المدارس",
    headline="نتعلم بالتجربة والبناء",
    body=POSTS["ar-labs"]["body"],
    foot_a=POSTS["ar-labs"]["foot_a"], foot_b=POSTS["ar-labs"]["foot_b"])

# Facebook version of the program post: same layout, different last line
POSTS["ar-facebook"] = dict(POSTS["ar"], body=POSTS["ar"]["body"].replace(
    '<p class="line">برمجة وروبوتات · فن رقمي · علوم واكتشاف · مهارات حياتية</p>',
    '<p class="line">مسجَّل في منظومة جيفن <span class="he">(גפ"ן)</span> · رقم البرنامج <b class="lat num">71946</b></p>'))


# Daily Facebook posts from 6 Dec 2026 (Arabic only; every post also becomes a story)
_FB = dict(dir="rtl", lang="ar", h1=84, seed=5, nodes=POSTS["ar-labs"]["nodes"], arcs=POSTS["ar-labs"]["arcs"],
           kicker="من داخل برامجنا في المدارس",
           foot_a='<span class="cta">للتواصل <b class="lat">054-878-8550</b></span>',
           foot_b='<span class="site lat">aiaj.xyz</span>')
POSTS["fb-sound"] = dict(_FB, photo="girls-sound-kit-show", top=600, zoom=1.3, cx=0.6,
    nodes=[("puzzle", 1012, 215, 96, "a"), ("sparkles", 1045, 340, 52, "m"), ("code-xml", 1012, 470, 88, "t"),
           ("cpu", 1045, 700, 52, "m"), ("rocket", 84, 904, 92, "a")],
    arcs=[(0, 1, -16), (1, 2, -16), (2, 3, -20)],
    fx=dict(seed=3, sparkles=12,
            net=dict(zone=[0.89, 0.38, 0.98, 0.49], n=6),
            frames=[dict(obj=0, pos="bottom")],
            holo=[dict(card=[600, 300], icon="audio-waveform", h=96, r=28)],
            panels=[dict(card=[690, 80], type="wave", w=170, tilt=3), dict(card=[690, 430], type="ai", w=150, tilt=-3)]),
    headline="دارة تسمع الصوت",
    body="""<div class="chips">
  <span class="chip"><i>{ic_zap}</i>مستشعرات</span>
  <span class="chip am"><i>{ic_blocks}</i>إلكترونيات</span>
  <span class="chip"><i>{ic_cog}</i>عمل جماعي</span>
</div>
<p class="line">حقيبة مستشعر الصوت · دارات · تجربة عملية</p>""")
POSTS["fb-light"] = dict(_FB, photo="circuit-light-sensor", top=420,
    fx=dict(seed=6, sparkles=16,
            frames=[dict(obj=0, pos="bottom")],
            holo=[dict(obj=0, icon="sun", h=110, r=30, color="a")],
            panels=[dict(card=[30, 470], type="sensor", w=160, tilt=-3), dict(card=[770, 500], type="chart", w=150, tilt=3)]),
    headline="دارة ترى الضوء",
    body="""<div class="chips">
  <span class="chip"><i>{ic_zap}</i>مستشعرات</span>
  <span class="chip am"><i>{ic_blocks}</i>إلكترونيات</span>
  <span class="chip"><i>{ic_cog}</i>قياس</span>
</div>
<p class="line">قراءة حقيقية على الشاشة: <b class="lat">228</b> لوكس</p>""")
POSTS["fb-range"] = dict(_FB, photo="boys-rangefinder-robot", top=640, zoom=1.35, cx=0.48,
    nodes=[("puzzle", 1012, 215, 96, "a"), ("bot", 330, 190, 100, "t"), ("flask-conical", 68, 236, 84, "t"), ("rocket", 84, 904, 92, "a"),
           ("code-xml", 1012, 470, 88, "t"), ("sparkles", 524, 146, 52, "m"), ("cog", 35, 720, 52, "m"), ("cpu", 1045, 760, 52, "m")],
    arcs=[(2, 1, -30), (1, 5, -20), (2, 6, 20), (6, 3, 10), (0, 4, -24), (4, 7, -16)],
    fx=dict(seed=9, sparkles=12,
            frames=[dict(obj=0, pos="bottom")],
            holo=[dict(obj=0, icon="radar", h=100, r=28)],
            panels=[dict(card=[40, 240], type="sensor", w=165, tilt=-3), dict(card=[730, 300], type="code", w=170, tilt=3)]),
    headline="روبوت يقيس المسافة",
    body="""<div class="chips">
  <span class="chip"><i>{ic_bot}</i>روبوتات</span>
  <span class="chip am"><i>{ic_zap}</i>مستشعرات</span>
  <span class="chip"><i>{ic_code}</i>برمجة</span>
</div>
<p class="line">مستشعر فوق صوتي يرسل موجة ويستقبل صداها</p>""")
POSTS["fb-snap"] = dict(_FB, photo="girls-snap-circuit-table", top=420,
    nodes=[("puzzle", 1012, 215, 96, "a"), ("bot", 818, 190, 100, "t"), ("flask-conical", 68, 236, 84, "t"), ("rocket", 84, 904, 92, "a"),
           ("code-xml", 1012, 470, 88, "t"), ("sparkles", 300, 150, 52, "m"), ("cog", 35, 720, 52, "m"), ("cpu", 1045, 760, 52, "m")],
    fx=dict(seed=12, sparkles=12,
            net=dict(zone=[0.87, 0.45, 0.99, 0.52], n=6),
            frames=[dict(obj=0, pos="bottom"), dict(obj=1, pos="bottom")],
            holo=[dict(obj=0, icon="zap", h=96, r=28, color="a")],
            panels=[dict(card=[740, 120], type="code", w=170, tilt=3), dict(card=[60, 470], type="ai", w=150, tilt=-3)]),
    headline="مهندسات المستقبل",
    body="""<div class="chips">
  <span class="chip"><i>{ic_zap}</i>إلكترونيات</span>
  <span class="chip am"><i>{ic_blocks}</i>تصميم</span>
  <span class="chip"><i>{ic_cap}</i>ثقة</span>
</div>
<p class="line">دارات كهربائية · دليل البناء · عمل جماعي</p>""")
POSTS["fb-cert"] = dict(_FB, photo="class-certificates", top=120,
    fx=dict(seed=15, sparkles=14,
            net=dict(zone=[0.30, 0.17, 0.62, 0.30], n=9),
            holo=[dict(card=[150, 150], icon="graduation-cap", h=90, r=30, color="a"), dict(card=[820, 140], icon="award", h=90, r=30)],
            panels=[dict(card=[690, 30], type="chart", w=150, tilt=3), dict(card=[40, 40], type="ai", w=150, tilt=-3)]),
    kicker="في ختام البرنامج",
    headline="لحظة الإنجاز",
    body="""<div class="chips">
  <span class="chip"><i>{ic_cap}</i>شهادات</span>
  <span class="chip am"><i>{ic_blocks}</i>مشاريع</span>
  <span class="chip"><i>{ic_cog}</i>فخر</span>
</div>
<p class="line">يوم ختامي يعرض فيه الطلاب مشاريعهم</p>""")

# Week of 13-19 Dec 2026 (Arabic, Facebook; every post also a story)
POSTS["fb-myrobot"] = dict(_FB, photo="girl-wedo-robot-2", top=560, zoom=1.3, cx=0.38,
    nodes=[("puzzle", 1012, 600, 96, "a"), ("bot", 330, 165, 100, "t"), ("flask-conical", 68, 236, 84, "t"), ("rocket", 84, 904, 92, "a"),
           ("code-xml", 1012, 420, 88, "t"), ("sparkles", 560, 146, 52, "m"), ("cog", 35, 720, 52, "m"), ("cpu", 1045, 790, 52, "m")],
    arcs=[(2, 1, -30), (1, 5, -20), (2, 6, 20), (6, 3, 10), (4, 0, -20), (0, 7, -16)],
    fx=dict(seed=21, sparkles=12,
            frames=[dict(obj=0, pos="bottom")],
            holo=[dict(card=[580, 340], icon="bot", h=100, r=30)],
            panels=[dict(card=[740, 300], type="code", w=170, tilt=3), dict(card=[110, 80], type="ai", w=150, tilt=-3)]),
    headline="هذا روبوتي!",
    body="""<div class="chips">
  <span class="chip"><i>{ic_bot}</i>روبوتات</span>
  <span class="chip am"><i>{ic_blocks}</i>بناء</span>
  <span class="chip"><i>{ic_code}</i>برمجة</span>
</div>
<p class="line">من قطع متفرّقة إلى روبوت يتحرّك ببرنامج يكتبه الطلاب بأنفسهم</p>""")
POSTS["fb-imagine"] = dict(_FB, photo="lego-wedo-table", top=600, zoom=1.45, cx=0.40, h1=72,
    nodes=[("puzzle", 580, 150, 96, "a"), ("bot", 200, 160, 100, "t"), ("flask-conical", 68, 300, 84, "t"), ("rocket", 84, 904, 92, "a"),
           ("code-xml", 770, 174, 88, "t"), ("sparkles", 400, 138, 52, "m"), ("cog", 35, 720, 52, "m"), ("cpu", 1040, 815, 52, "m")],
    arcs=[(1, 5, -20), (5, 0, -20), (0, 4, -20), (2, 1, -30), (2, 6, 20), (6, 3, 10)],
    fx=dict(seed=24, sparkles=12,
            frames=[dict(obj=0, pos="top"), dict(obj=1, pos="top")],
            holo=[dict(card=[150, 300], icon="lightbulb", h=96, r=28, color="a")],
            panels=[dict(card=[40, 470], type="code", w=170, tilt=-3), dict(card=[400, 90], type="ai", w=150, tilt=3)]),
    headline="نبدأ بالدليل… ونكمل بالخيال",
    body="""<div class="chips">
  <span class="chip"><i>{ic_blocks}</i>بناء</span>
  <span class="chip am"><i>{ic_idea}</i>خيال</span>
  <span class="chip"><i>{ic_code}</i>برمجة</span>
</div>
<p class="line">نتبع خطوات البناء أولاً، ثم نضيف أفكارنا الخاصة</p>""")
POSTS["fb-debug"] = dict(_FB, photo="girls-sound-kit-build", top=760, zoom=1.4, cx=0.42,
    fx=dict(seed=27, sparkles=12,
            frames=[dict(obj=0, pos="bottom")],
            holo=[dict(card=[720, 380], icon="wrench", h=96, r=28, color="a")],
            panels=[dict(card=[700, 150], type="code", w=170, tilt=3), dict(card=[40, 430], type="wave", w=160, tilt=-3)]),
    headline="نجرّب… نخطئ… ونصلح",
    body="""<div class="chips">
  <span class="chip"><i>{ic_zap}</i>تجربة</span>
  <span class="chip am"><i>{ic_fix}</i>إصلاح</span>
  <span class="chip"><i>{ic_cog}</i>تفكير منطقي</span>
</div>
<p class="line">كل خطأ في الدارة درس جديد في التفكير</p>""")
POSTS["fb-team"] = dict(_FB, photo="girls-circuit-board", top=506, zoom=1.6, cx=0.58, h1=76,
    nodes=[("puzzle", 1012, 215, 96, "a"), ("bot", 1000, 620, 100, "t"), ("flask-conical", 68, 236, 84, "t"), ("rocket", 84, 904, 92, "a"),
           ("code-xml", 1012, 420, 88, "t"), ("sparkles", 60, 480, 52, "m"), ("cog", 35, 720, 52, "m"), ("cpu", 1045, 780, 52, "m")],
    arcs=[(0, 4, -24), (4, 1, -20), (1, 7, -16), (2, 5, 20), (5, 6, 20), (6, 3, 10)],
    fx=dict(seed=30, sparkles=12,
            frames=[dict(obj=0, pos="bottom")],
            holo=[dict(card=[860, 300], icon="users", h=96, r=28)],
            panels=[dict(card=[20, 300], type="ai", w=150, tilt=-3), dict(card=[760, 520], type="chart", w=150, tilt=3)]),
    headline="فريق واحد… وأدوار كثيرة",
    body="""<div class="chips">
  <span class="chip"><i>{ic_users}</i>عمل جماعي</span>
  <span class="chip am"><i>{ic_cog}</i>تصميم</span>
  <span class="chip"><i>{ic_zap}</i>دارات</span>
</div>
<p class="line">من يصمّم، ومن يوصل الأسلاك، ومن يعرض النتيجة</p>""")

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
.fx{position:absolute;left:0;top:0;pointer-events:none}
.scan{position:absolute;left:0;right:0;height:46px;margin-top:-44px;background:linear-gradient(180deg,rgba(46,230,197,0),rgba(46,230,197,.20));border-bottom:2.5px solid rgba(127,242,221,.95);box-shadow:0 6px 18px rgba(46,230,197,.55)}
.chip-ai{position:absolute;display:flex;align-items:center;gap:9px;padding:7px 14px 7px 10px;border-radius:12px;background:rgba(6,14,32,.80);border:1.6px solid rgba(46,230,197,.9);color:#fff;font-size:19px;font-weight:700;white-space:nowrap;box-shadow:0 0 18px rgba(46,230,197,.5)}
[dir=rtl] .chip-ai{padding:5px 10px 5px 14px;font-size:21px}
.chip-ai i{width:24px;height:24px;display:block;color:#2EE6C5}
.chip-ai .dot{width:9px;height:9px;border-radius:50%;background:#2EE6C5;box-shadow:0 0 8px #2EE6C5}
.chip-ai.am{border-color:rgba(255,181,71,.95);box-shadow:0 0 18px rgba(255,181,71,.5)}
.chip-ai.am i{color:#FFB547}
.chip-ai.am .dot{background:#FFB547;box-shadow:0 0 8px #FFB547}
.holo{position:absolute;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;border:2px solid rgba(255,255,255,.9);background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.35),rgba(46,230,197,.45) 50%,rgba(11,21,48,.75) 100%);box-shadow:0 0 0 6px rgba(46,230,197,.2),0 0 34px rgba(46,230,197,.95)}
.holo.am{background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.35),rgba(255,181,71,.5) 50%,rgba(11,21,48,.75) 100%);box-shadow:0 0 0 6px rgba(255,181,71,.22),0 0 34px rgba(255,181,71,.95)}
.holo span{width:52%;height:52%;display:block;filter:drop-shadow(0 0 6px #fff)}
.panel{position:absolute;padding:10px 12px 12px;border-radius:16px;background:linear-gradient(160deg,rgba(22,44,88,.78),rgba(8,16,38,.66));border:1.6px solid rgba(127,242,221,.8);box-shadow:0 0 26px rgba(46,230,197,.5),inset 0 0 18px rgba(46,230,197,.14);color:#fff;direction:ltr;font-family:"Grotesk",sans-serif}
.panel .ph{display:flex;align-items:center;gap:8px;font-size:15px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#7FF2DD;margin-bottom:8px}
.panel .ph svg{width:22px;height:22px}
.panel .blk{font-size:15px;font-weight:700;padding:5px 10px;border-radius:7px;margin-top:5px;color:#0B1530;white-space:nowrap}
.panel .blk.y{background:#FFB547}
.panel .blk.t{background:#2EE6C5;margin-left:12px}
.panel .blk.b{background:#8FB4FF;margin-left:12px}
.panel .bars{display:flex;align-items:flex-end;gap:6px;height:54px}
.panel .bars i{flex:1;border-radius:3px;background:linear-gradient(180deg,#7FF2DD,#2EE6C5)}
.panel .bars.wv{align-items:center}
.panel .bars.wv i{background:linear-gradient(180deg,#FFD79A,#FFB547)}
.panel .spark{width:100%;height:auto;display:block}
.panel .dl{font-family:"DejaVu Sans Mono","Liberation Mono",monospace;font-size:12.5px;line-height:1.75;color:#DCE6F5;white-space:nowrap}
.panel .dl b{color:#8FB4FF;font-weight:700}
.panel .dl i{font-style:normal;color:#2EE6C5;font-weight:700}
.panel.ar{direction:rtl;font-family:"Plex Arabic",sans-serif}
.panel.ar .ph{letter-spacing:0;text-transform:none;font-size:17px;font-weight:700}
.panel.ar .blk{font-size:16px;font-weight:700;padding:4px 10px}
.panel.ar .blk.t,.panel.ar .blk.b{margin-left:0;margin-right:12px}
.panel.ar .spark{transform:scaleX(-1)}
"""

MOTIF = """<svg class="motif" aria-hidden="true" width="620" height="620" viewBox="0 0 620 620"><g fill="none" stroke="#182A57" stroke-width="2"><circle cx="310" cy="310" r="300"/><circle cx="310" cy="310" r="225"/><circle cx="310" cy="310" r="150"/><path d="M310 10 V160 M310 460 V610 M10 310 H160 M460 310 H610"/><path d="M98 98 L204 204 M522 98 L416 204 M98 522 L204 416 M522 522 L416 416"/></g></svg>"""


# Professional training (Mazin, 9 Dec 2026: the Academy LinkedIn page also focuses on training professionals and
# professional development, ENGLISH ONLY). Photo: his AI-generated workshop illustration, faces blurred like every photo.
_PRO_NODES = [("briefcase-business", 68, 215, 96, "t"), ("code-xml", 262, 190, 100, "w"), ("brain-circuit", 850, 190, 92, "t"),
              ("rocket", 1012, 226, 84, "a"), ("graduation-cap", 996, 904, 92, "a"),
              ("sparkles", 556, 146, 52, "m"), ("cog", 1046, 566, 52, "m"), ("database", 35, 372, 52, "m"), ("chart-line", 35, 650, 52, "m")]
_PRO_ARCS = [(0, 1, -26), (1, 2, -88), (2, 3, -30), (3, 4, -84), (0, 7, 24), (7, 8, 10)]
POSTS["en-pro-training"] = dict(
    dir="ltr", photo="pro-workshop-illustration", top=0, zoom=1.25, cx=0.56, seed=21, h1=68,
    nodes=_PRO_NODES, arcs=_PRO_ARCS,
    fx=dict(seed=8, sparkles=16,
            net=dict(zone=[0.20, 0.01, 0.62, 0.16], n=12),
            frames=[dict(obj=1, pos="bottom")],
            holo=[dict(card=[860, 600], icon="brain-circuit", h=100, r=28)],
            panels=[dict(card=[156, 120], type="dev", w=212, tilt=-4), dict(card=[868, 520], type="ai", w=150, tilt=3)]),
    kicker="Professional training",
    headline="AI skills for<br>professionals and teams.",
    body="""<div class="chips">
  <span class="chip"><i>{ic_brief}</i>Professionals</span>
  <span class="chip am"><i>{ic_code}</i>Developers</span>
  <span class="chip"><i>{ic_bldg}</i>Organizations</span>
</div>
<p class="line">Machine learning · Data science · AI integration · Full-stack</p>""",
    foot_a='<span class="site lat">aiaj.xyz</span>',
    foot_b='<span class="where">ai.academy.jerusalem@gmail.com</span>',
)
POSTS["en-pro-teams"] = dict(
    dir="ltr", photo="pro-workshop-illustration", top=40, zoom=1.7, cx=0.74, seed=29, h1=68,
    nodes=[("users", 68, 215, 96, "t"), ("presentation", 262, 190, 100, "w"), ("target", 850, 190, 92, "a"),
           ("workflow", 1012, 226, 84, "t"), ("award", 996, 904, 92, "a"),
           ("sparkles", 556, 146, 52, "m"), ("cog", 1046, 566, 52, "m"), ("lightbulb", 35, 372, 52, "m"), ("chart-line", 35, 650, 52, "m")],
    arcs=_PRO_ARCS,
    fx=dict(seed=12, sparkles=14,
            net=dict(zone=[0.42, 0.06, 0.70, 0.20], n=10),
            frames=[dict(obj=2, pos="bottom")],
            holo=[dict(card=[884, 610], icon="bot", h=96, r=26, color="a")],
            panels=[dict(card=[770, 150], type="dev", w=212, tilt=3), dict(card=[250, 600], type="chart", w=150, tilt=-3)]),
    kicker="Professional development",
    headline="Train your team<br>to work with AI.",
    body="""<div class="chips">
  <span class="chip"><i>{ic_users}</i>Team workshops</span>
  <span class="chip am"><i>{ic_target}</i>Tailored programs</span>
  <span class="chip"><i>{ic_flow}</i>AI adoption</span>
</div>
<p class="line">Hands-on · Built for your team's level and field</p>""",
    foot_a='<span class="site lat">aiaj.xyz</span>',
    foot_b='<span class="where">ai.academy.jerusalem@gmail.com</span>',
)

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
    src = find_photo(p['photo'])
    T = prep_photo(src, f"{HERE}/out/photo_{lang}.jpg", p["top"], do_grade=bool(p.get("fx")), zoom=p.get("zoom", 1.0), cx=p.get("cx", 0.5))
    layer, heads = fx_html(p["fx"], T, photo_meta(src), p.get("lang", lang)) if p.get("fx") else ("", head_boxes(T, photo_meta(src)))
    HEADS[lang] = [[h[0] + CARD["x"], h[1] + CARD["y"], h[2] + CARD["x"], h[3] + CARD["y"]] for h in heads]
    body = p["body"].format(ic_blocks=icon("blocks"), ic_cap=icon("graduation-cap"), ic_cog=icon("cog"),
                            ic_zap=icon("zap"), ic_bot=icon("bot"), ic_code=icon("code-xml"),
                            ic_brief=icon("briefcase-business"), ic_bldg=icon("building-2"), ic_users=icon("users"),
                            ic_target=icon("target"), ic_flow=icon("workflow"),
                            ic_idea=icon("lightbulb"), ic_fix=icon("wrench"))
    h1s = f' style="font-size:{p["h1"]}px"' if "h1" in p else ""
    nodes = "".join(f'<div class="ic {c}" data-n="node{i}:{n}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px"><span>{icon(n)}</span></div>' for i, (n, x, y, s, c) in enumerate(p["nodes"]))
    return f"""<!doctype html><html lang="{p.get('lang', lang)}"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="stage" dir="{p['dir']}">
  <div class="bgglow"></div>{MOTIF}
  <header>
    <div class="brand"><div class="logo"><img src="{LOGO}" alt=""></div>
      <div class="names"><span class="n1">AI Academy MENA</span><span class="n2">أكاديمية الذكاء الاصطناعي</span></div></div>
  </header>
  <div class="card"><img src="out/photo_{lang}.jpg" alt=""><div class="shade"></div>{layer}</div>
  {arcs_svg(p['nodes'], p['arcs'], p.get('seed', 5))}
  {nodes}
  <section class="text">
    <div class="kicker">{p['kicker']}</div>
    <h1{h1s}>{p['headline']}</h1>
    {body}
  </section>
  <footer><div class="rule"></div><div class="row">{p['foot_a']}{p['foot_b']}</div></footer>
</div></body></html>"""


HEADS = {}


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
            on_faces = pg.evaluate("""heads => {
              const R = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
              const hit = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
              const out = [];
              for (const e of document.querySelectorAll('.ic, .fx-item')) {
                if (e.dataset.n === 'net' || e.dataset.n === 'sparkles') continue;
                const r = R(e);
                heads.forEach((h, i) => { if (hit(r, h)) out.push((e.dataset.n || e.className.split(' ')[0]) + ' x head' + i); });
              }
              return out;
            }""", HEADS.get(lang, []))
            info["on_faces"] = on_faces
            print(lang, info, os.path.getsize(f"{HERE}/out/academy-{lang}.jpg") // 1024, "KB")
        b.close()


main()
