#!/usr/bin/env python3
"""Render the Nabeeh carousel (carousel.html) to PNG pages and one PDF for a LinkedIn document post.

usage: render_carousel.py OUT_PDF [--pages 1,2] [--scale 2] [--src PAGE.html] [--title "PDF title"]
Writes out/page-NN.png (preview, 1080x1350) next to this script (out/<src name>-NN.png with --src), and OUT_PDF built from
2x JPEG pages (2160x2700) so the text stays sharp when LinkedIn shows the document.
Placeholders in carousel.html: {{icon:NAME}} (lucide-static), {{hdr:PILL}}, {{ftr:swipe|url}},
{{rings:CX,CY}}, {{wave}}, {{netlines}}, {{netnodes}}, {{callwave}}, {{stars}}, {{flowlines}}, {{lanes}}.
"""
import io, math, os, random, re, sys
import img2pdf
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.join(HERE, "node_modules/lucide-static/icons")


def icon(name):
    svg = open(os.path.join(ICONS, f"{name}.svg")).read()
    svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S).strip()
    svg = re.sub(r'\s(width|height)="\d+"', "", svg, count=2)
    return svg.replace('class="lucide', 'class="i lucide', 1)


def hdr(pill):
    return ('<header class="hdr"><div class="lock"><img src="assets/logo_mark.png" alt="">'
            '<span class="bA">Nabeeh</span><span class="sep"></span><span class="bB">نبيه</span></div>'
            f'<div class="pill">{pill}</div></header>')


def ftr(kind):
    right = ('<span class="url">nabeehagent.ai</span>' if kind == "url"
             else f'<span class="swipe">Swipe {icon("chevrons-right")}</span>')
    return f'<footer class="ftr"><div class="rule"></div><div class="row"><span>More than answers. It acts.</span>{right}</div></footer>'


def rings(cx, cy):
    cs = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="rgba(55,230,255,{a})" stroke-width="1.5"/>'
                 for r, a in ((150, .13), (290, .11), (430, .09), (570, .07), (710, .05)))
    return f'<svg class="rings" style="left:0;top:0" width="1080" height="1350" viewBox="0 0 1080 1350">{cs}</svg>'


def wave():
    """ECG trace on the left that turns into voice bars on the right."""
    y0 = 100
    pts = [(0, y0)]
    def beat(x):
        return [(x, y0), (x + 14, y0 - 10), (x + 28, y0), (x + 44, y0), (x + 52, y0 + 16), (x + 62, y0 - 86),
                (x + 74, y0 + 44), (x + 84, y0), (x + 104, y0), (x + 122, y0 - 18), (x + 142, y0)]
    for x in (40, 230):
        pts += beat(x)
    pts += [(420, y0)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out = ['<defs><linearGradient id="wg" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#1b6cff"/>'
           '<stop offset=".5" stop-color="#2aa8ff"/><stop offset="1" stop-color="#37e6ff"/></linearGradient>'
           '<filter id="wglow" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="5" result="b"/>'
           '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
           f'<path d="{d}" fill="none" stroke="url(#wg)" stroke-width="5" stroke-linejoin="round" stroke-linecap="round" filter="url(#wglow)"/>']
    rnd = random.Random(40000)
    x, i = 440, 0
    while x <= 914:
        k = (x - 440) / 474
        env = 0.35 + 0.65 * math.sin(math.pi * min(1, k * 1.15)) ** 0.8
        h = max(14, (28 + 120 * env) * (0.55 + 0.45 * rnd.random()))
        out.append(f'<rect x="{x - 5}" y="{y0 - h / 2:.1f}" width="10" height="{h:.1f}" rx="5" fill="url(#wg)" filter="url(#wglow)" opacity="{0.55 + 0.45 * k:.2f}"/>')
        x += 17; i += 1
    return "".join(out)


HUB = (540, 858)
NET = [  # (x, y of circle centre, label, icon, external?)
    (540, 600, "Hospitals", "hospital", False),
    (898, 760, "External<br>hospitals", "hospital", True),
    (770, 1046, "Labs", "flask-conical", False),
    (310, 1046, "Clinics", "stethoscope", False),
    (182, 760, "Medical<br>centers", "building-2", False),
]


def netlines():
    out = ['<defs><radialGradient id="pk"><stop offset="0" stop-color="#bff6ff"/><stop offset=".35" stop-color="#37e6ff"/>'
           '<stop offset="1" stop-color="#37e6ff" stop-opacity="0"/></radialGradient></defs>']
    ring = [(x, y) for x, y, *_ in NET]
    for i in range(len(ring)):
        (x1, y1), (x2, y2) = ring[i], ring[(i + 1) % len(ring)]
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="rgba(120,180,255,.16)" stroke-width="2" stroke-dasharray="3 10" stroke-linecap="round"/>')
    for j, (x, y, *_r) in enumerate(NET):
        out.append(f'<line x1="{HUB[0]}" y1="{HUB[1]}" x2="{x}" y2="{y}" stroke="rgba(55,230,255,.45)" stroke-width="3"/>')
        for f in ((0.32, 0.7) if j % 2 == 0 else (0.55,)):
            px, py = HUB[0] + (x - HUB[0]) * f, HUB[1] + (y - HUB[1]) * f
            out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="16" fill="url(#pk)"/><circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="#dffaff"/>')
    return "".join(out)


def netnodes():
    out = []
    for i, (x, y, label, ic, ext) in enumerate(NET):
        side = " side" if i == 0 else ""      # the top node's label sits beside it, clear of the hub line
        out.append(f'<div class="node{side}" style="left:{x}px;top:{y - 58}px"><div class="ic{" ext" if ext else ""}">{icon(ic)}</div>'
                   f'<div class="nl">{label}</div></div>')
    return "".join(out)


def callwave():
    out = ['<line x1="14" y1="64" x2="380" y2="64" stroke="rgba(55,230,255,.55)" stroke-width="3" stroke-dasharray="2 12" stroke-linecap="round"/>',
           '<path d="M372,52 L388,64 L372,76" fill="none" stroke="#37e6ff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>']
    rnd = random.Random(7)
    for k in range(13):
        x = 128 + k * 12
        h = 10 + 46 * math.sin(math.pi * (k + 0.5) / 13) * (0.6 + 0.4 * rnd.random())
        out.append(f'<rect x="{x - 3.5}" y="{64 - h / 2:.1f}" width="7" height="{h:.1f}" rx="3.5" fill="#37e6ff"/>')
    return "".join(out)


def stars():
    rnd = random.Random(2340)
    s = []
    for _ in range(70):
        x, y = rnd.uniform(20, 1060), rnd.uniform(150, 1180)
        r = rnd.choice((1, 1, 1.4, 1.8, 2.3))
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#dbe8ff" opacity="{rnd.uniform(.12, .45):.2f}"/>')
    return f'<svg class="rings" style="left:0;top:0" width="1080" height="1350">{"".join(s)}</svg>'


def flowlines():
    out = ['<defs><radialGradient id="pk2"><stop offset="0" stop-color="#bff6ff"/><stop offset=".35" stop-color="#37e6ff"/>'
           '<stop offset="1" stop-color="#37e6ff" stop-opacity="0"/></radialGradient></defs>']
    for x1, x2 in ((256, 452), (628, 824)):
        out.append(f'<line x1="{x1}" y1="902" x2="{x2}" y2="902" stroke="rgba(55,230,255,.6)" stroke-width="3.5" stroke-dasharray="2 13" stroke-linecap="round"/>')
        out.append(f'<path d="M{x2 - 14},890 L{x2},902 L{x2 - 14},914" fill="none" stroke="#37e6ff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')
        px = (x1 + x2) / 2
        out.append(f'<circle cx="{px}" cy="902" r="18" fill="url(#pk2)"/><circle cx="{px}" cy="902" r="5" fill="#dffaff"/>')
    return "".join(out)


LANES = [  # name, stages, index of the flagged stage or None, flag kind
    ("Appointment confirmation", ["Request", "Clinic", "Confirmed", "Patient informed"], None, None),
    ("Lab result", ["Request", "Lab · delayed", "Results ready", "Doctor notified"], 1, "amb"),
    ("Medical center{{arrow}}hospital lab", ["Request", "Received", "Result · stuck", "Center updated"], 2, "red"),
]


def lanes():
    html = []
    for name, stages, flag, kind in LANES:
        n = len(stages)
        dots, segs = [], []
        for i, label in enumerate(stages):
            if flag is None or i < flag:
                cls, scls = "", ""
            elif i == flag:
                cls, scls = kind, kind
            else:
                cls, scls = "pend", ""
            pos = " first" if i == 0 else " last" if i == n - 1 else ""
            dots.append(f'<div class="stg{pos}" style="left:{14 + i * (844 - 28) / (n - 1):.1f}px"><div class="d {cls}"></div><div class="s {scls}">{label}</div></div>')
        # coloured track up to the last reached stage (cyan), then the flagged segment
        w = 844 - 28
        step = w / (n - 1)
        reach = (n - 1) if flag is None else flag
        cy_end = (reach - (0 if flag is None else 1)) * step
        segs.append(f'<div class="seg" style="left:14px;width:{cy_end:.0f}px;background:var(--cy)"></div>')
        if flag is not None:
            col = "var(--amb)" if kind == "amb" else "var(--red)"
            segs.append(f'<div class="seg" style="left:{14 + cy_end:.0f}px;width:{step:.0f}px;background:linear-gradient(90deg,var(--cy),{col})"></div>')
        name = name.replace("{{arrow}}", icon("arrow-right"))
        html.append(f'<div class="lane"><div class="ln">{name}</div><div class="stages">{"".join(segs)}{"".join(dots)}</div></div>')
    return "".join(html)


ROUTE = ["Request", "Minimum data", "Result ready", "Nabeeh calls", "In view"]


def route(cur):
    """Five-stop progress route for step pages; stop `cur` (1-5) is lit."""
    w = 920 - 28
    xs = [14 + w * i / 4 for i in range(5)]
    h = '<div class="route"><div class="ln"></div>' + f'<div class="done" style="width:{xs[cur - 1] - 14:.0f}px"></div>'
    for i, x in enumerate(xs, 1):
        cls = "on" if i == cur else "past" if i < cur else ""
        h += f'<div class="rs {cls}" style="left:{x:.0f}px"></div>'
        pos = " first" if i == 1 else " last" if i == 5 else ""
        h += f'<div class="lb{" on" if i == cur else ""}{pos}" style="left:{x:.0f}px">{ROUTE[i - 1]}</div>'
    return h + "</div>"


def build(src):
    h = open(src, encoding="utf-8").read()
    h = re.sub(r"\{\{icon:([\w-]+)\}\}", lambda m: icon(m.group(1)), h)
    h = re.sub(r"\{\{hdr:([^}]*)\}\}", lambda m: hdr(m.group(1)), h)
    h = re.sub(r"\{\{ftr:(\w+)\}\}", lambda m: ftr(m.group(1)), h)
    h = re.sub(r"\{\{rings:(\d+),(\d+)\}\}", lambda m: rings(int(m.group(1)), int(m.group(2))), h)
    h = re.sub(r"\{\{route:(\d)\}\}", lambda m: route(int(m.group(1))), h)
    for key, fn in (("wave", wave), ("netlines", netlines), ("netnodes", netnodes), ("callwave", callwave),
                    ("stars", stars), ("flowlines", flowlines), ("lanes", lanes)):
        h = h.replace("{{%s}}" % key, fn())
    left = re.findall(r"\{\{[^}]*\}\}", h)
    if left:
        sys.exit(f"unfilled placeholders: {left}")
    return h


def main():
    args = sys.argv[1:]
    out_pdf = args[0]
    pages, scale = None, 2
    if "--pages" in args:
        pages = [int(p) for p in args[args.index("--pages") + 1].split(",")]
    if "--scale" in args:
        scale = int(args[args.index("--scale") + 1])
    src = os.path.abspath(args[args.index("--src") + 1]) if "--src" in args else os.path.join(HERE, "carousel.html")
    title = args[args.index("--title") + 1] if "--title" in args else "Nabeeh in production · Dec 2026"
    stem = "page" if "--src" not in args else os.path.splitext(os.path.basename(src))[0]
    built = os.path.join(HERE, stem + ".built.html")
    open(built, "w", encoding="utf-8").write(build(src))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    jpgs = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none"])
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=scale)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"file://{built}")
        pg.wait_for_function("document.body.dataset.fit !== undefined", timeout=15000)
        pg.wait_for_timeout(300)
        print("cover number width:", pg.evaluate("document.body.dataset.fit"))
        slides = pg.query_selector_all("section.slide")
        for n, el in enumerate(slides, 1):
            if pages and n not in pages:
                continue
            png = el.screenshot(type="png")
            im = Image.open(io.BytesIO(png)).convert("RGB")
            im.resize((1080, 1350), Image.LANCZOS).save(os.path.join(HERE, f"out/{stem}-{n:02d}.png"))
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=92, subsampling=0, optimize=True)
            jpgs.append(buf.getvalue())
        b.close()
    if errs:
        print("page errors:", errs)
    if not pages:
        layout = img2pdf.get_layout_fun((img2pdf.px_to_pt(1080 * scale, 72 * scale), img2pdf.px_to_pt(1350 * scale, 72 * scale)))
        with open(out_pdf, "wb") as f:
            f.write(img2pdf.convert(jpgs, layout_fun=layout, title=title, author="Nabeeh"))
        print(f"wrote {out_pdf}: {len(jpgs)} pages, {os.path.getsize(out_pdf) / 1e6:.2f} MB")
    print("pages:", ", ".join(f"out/{stem}-{n:02d}.png" for n in (pages or range(1, len(slides) + 1))))


if __name__ == "__main__":
    main()
