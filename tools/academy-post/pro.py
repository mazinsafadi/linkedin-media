#!/usr/bin/env python3
"""AI Academy MENA: professional-training posts (no photos), in the Academy look.

usage:
  python3 pro.py KEY [KEY ...]     # render out/pro-KEY.jpg (single images) or out/pro-KEY-NN.jpg + out/pro-KEY.pdf (carousels)
  python3 pro.py all

Keys live in PAGES (single images) and DECKS (LinkedIn document carousels, 2x pages in the PDF).
Look: navy #0B1530, teal #2EE6C5, amber #FFB547, Space Grotesk + IBM Plex Sans Arabic, lucide icons.
Rules: no faces (there are no photos here), AI layer on every page (grid, constellation, glass panels),
only verified facts (see /home/claude/ops/weekly-posts.md "Professional training").
Professional-training posts are English only (Mazin, 9 Dec 2026).
"""
import io
import math
import os
import random
import re
import sys

import img2pdf
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
ICONS = os.path.join(HERE, "node_modules/lucide-static/icons")
NABEEH_MARK = os.path.join(HERE, "../nabeeh-post/assets/logo_mark.png")

CSS = r"""
@font-face{font-family:"Plex Arabic";font-weight:400;src:url("node_modules/@fontsource/ibm-plex-sans-arabic/files/ibm-plex-sans-arabic-arabic-400-normal.woff2") format("woff2")}
@font-face{font-family:"Plex Arabic";font-weight:500;src:url("node_modules/@fontsource/ibm-plex-sans-arabic/files/ibm-plex-sans-arabic-arabic-500-normal.woff2") format("woff2")}
@font-face{font-family:"Plex Arabic";font-weight:600;src:url("node_modules/@fontsource/ibm-plex-sans-arabic/files/ibm-plex-sans-arabic-arabic-600-normal.woff2") format("woff2")}
@font-face{font-family:"Plex Arabic";font-weight:700;src:url("node_modules/@fontsource/ibm-plex-sans-arabic/files/ibm-plex-sans-arabic-arabic-700-normal.woff2") format("woff2")}
@font-face{font-family:"Grotesk";font-weight:500;src:url("node_modules/@fontsource/space-grotesk/files/space-grotesk-latin-500-normal.woff2") format("woff2")}
@font-face{font-family:"Grotesk";font-weight:700;src:url("node_modules/@fontsource/space-grotesk/files/space-grotesk-latin-700-normal.woff2") format("woff2")}
*{box-sizing:border-box}
html,body{margin:0;background:#0B1530}
#stage{position:relative;width:1080px;height:1350px;overflow:hidden;background:#0B1530;color:#F2F5FA;font-family:"Grotesk","Plex Arabic",sans-serif}
#stage[dir=rtl]{font-family:"Plex Arabic","Grotesk",sans-serif}
.lat{font-family:"Grotesk",sans-serif;direction:ltr;unicode-bidi:isolate}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(46,230,197,.055) 1.5px,transparent 1.5px),linear-gradient(90deg,rgba(46,230,197,.055) 1.5px,transparent 1.5px);background-size:60px 60px;-webkit-mask-image:radial-gradient(ellipse 75% 60% at 78% 18%,#000 0%,transparent 75%)}
[dir=rtl] .grid{-webkit-mask-image:radial-gradient(ellipse 75% 60% at 22% 18%,#000 0%,transparent 75%)}
.glow1{position:absolute;right:-300px;top:-320px;width:1000px;height:1000px;background:radial-gradient(closest-side,rgba(46,230,197,.17),rgba(46,230,197,0) 72%)}
[dir=rtl] .glow1{right:auto;left:-300px}
.glow2{position:absolute;left:-360px;bottom:-380px;width:1000px;height:1000px;background:radial-gradient(closest-side,rgba(255,181,71,.10),rgba(255,181,71,0) 70%)}
[dir=rtl] .glow2{left:auto;right:-360px}
.net{position:absolute;left:0;top:0;pointer-events:none}
header{position:absolute;left:64px;right:64px;top:40px;height:84px;display:flex;align-items:center;justify-content:space-between}
.brand{display:flex;align-items:center;gap:18px}
.logo{width:84px;height:84px;border-radius:22px;background:#000C7C;overflow:hidden;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 2px rgba(46,230,197,.45),0 0 26px rgba(46,230,197,.28)}
.logo img{width:92%;height:auto;display:block}
.names{display:flex;flex-direction:column;gap:3px}
.names .n1{font-family:"Grotesk",sans-serif;font-weight:700;font-size:31px;letter-spacing:.2px;direction:ltr;line-height:1.1}
.names .n2{font-family:"Plex Arabic",sans-serif;font-weight:500;font-size:22px;color:#A9B6D3;direction:rtl;line-height:1.25}
[dir=rtl] .names{align-items:flex-start}
[dir=ltr] .names .n2{text-align:left}
.pill{display:flex;align-items:center;gap:10px;border:2px solid rgba(46,230,197,.7);background:rgba(46,230,197,.10);color:#2EE6C5;border-radius:999px;padding:9px 22px;font-weight:700;font-size:21px;letter-spacing:.14em;text-transform:uppercase;white-space:nowrap}
.pill svg{width:26px;height:26px}
[dir=rtl] .pill{letter-spacing:0;font-size:25px;font-weight:600}
.kicker{font-family:"Grotesk",sans-serif;font-weight:700;font-size:24px;letter-spacing:.16em;text-transform:uppercase;color:#2EE6C5}
[dir=rtl] .kicker{font-family:"Plex Arabic",sans-serif;font-weight:600;font-size:31px;letter-spacing:0}
h1{margin:12px 0 0;font-family:"Grotesk",sans-serif;font-weight:700;font-size:76px;line-height:1.05;letter-spacing:-.022em;color:#fff}
[dir=rtl] h1{font-family:"Plex Arabic",sans-serif;font-size:86px;line-height:1.25;letter-spacing:0;margin-top:4px}
h1 em{font-style:normal;color:#2EE6C5}
.sub{margin:22px 0 0;font-size:29px;font-weight:500;color:#C9D3E6;line-height:1.4}
[dir=rtl] .sub{font-size:31px;line-height:1.55;margin-top:14px}
.glass{background:linear-gradient(180deg,rgba(255,255,255,.075),rgba(255,255,255,.028));border:1.5px solid rgba(169,182,211,.30);border-radius:32px;box-shadow:0 24px 60px rgba(0,0,0,.38),inset 0 1px 0 rgba(255,255,255,.10)}
.ring{flex:none;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;border:2.5px solid rgba(255,255,255,.92)}
.ring.t{background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.34),rgba(46,230,197,.40) 46%,rgba(11,21,48,.90) 100%);box-shadow:0 0 0 7px rgba(46,230,197,.18),0 0 34px rgba(46,230,197,.75),inset 0 0 20px rgba(255,255,255,.26)}
.ring.a{background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.36),rgba(255,181,71,.46) 46%,rgba(11,21,48,.90) 100%);box-shadow:0 0 0 7px rgba(255,181,71,.20),0 0 34px rgba(255,181,71,.8),inset 0 0 20px rgba(255,255,255,.26)}
.ring.w{background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.40),rgba(122,167,255,.44) 46%,rgba(11,21,48,.90) 100%);box-shadow:0 0 0 7px rgba(122,167,255,.20),0 0 34px rgba(122,167,255,.8),inset 0 0 20px rgba(255,255,255,.26)}
.ring svg{width:50%;height:50%;filter:drop-shadow(0 0 7px rgba(255,255,255,.9))}
.i{stroke-width:1.9}
.tag{flex:none;align-self:center;border-radius:999px;padding:9px 20px;font-size:24px;font-weight:700;white-space:nowrap;border:2px solid rgba(255,181,71,.8);background:rgba(255,181,71,.12);color:#FFB547}
.tag.t{border-color:rgba(46,230,197,.75);background:rgba(46,230,197,.10);color:#2EE6C5}
[dir=rtl] .tag{font-size:25px;font-weight:600}
.chip{display:inline-flex;align-items:center;gap:10px;padding:11px 22px;border-radius:999px;border:2px solid rgba(46,230,197,.6);background:rgba(46,230,197,.09);font-size:27px;font-weight:700;white-space:nowrap}
.chip.am{border-color:rgba(255,181,71,.75);background:rgba(255,181,71,.10)}
[dir=rtl] .chip{font-weight:600;font-size:28px}
.band{display:flex;align-items:center;gap:22px;padding:22px 28px;border-radius:26px;border:2px solid rgba(46,230,197,.55);background:linear-gradient(90deg,rgba(46,230,197,.14),rgba(46,230,197,.04))}
[dir=rtl] .band{background:linear-gradient(270deg,rgba(46,230,197,.14),rgba(46,230,197,.04))}
.band img{width:62px;height:auto;flex:none;filter:drop-shadow(0 0 12px rgba(55,230,255,.55))}
.band .bt{font-size:27px;font-weight:600;line-height:1.35;color:#F2F5FA}
.band .bt b{color:#2EE6C5}
[dir=rtl] .band .bt{font-size:29px}
footer{position:absolute;left:64px;right:64px;bottom:44px;display:flex;flex-direction:column;gap:18px}
footer .rule{height:1.5px;background:rgba(169,182,211,.28)}
footer .row{display:flex;align-items:center;justify-content:space-between}
.site{font-size:31px;font-weight:700;color:#2EE6C5}
.mail{font-size:26px;font-weight:500;color:#A9B6D3}
.swipe{display:flex;align-items:center;gap:10px;font-size:27px;font-weight:700;color:#FFB547}
.swipe svg{width:34px;height:34px}
.mono{font-family:"DejaVu Sans Mono","Liberation Mono",monospace;direction:ltr;text-align:left;unicode-bidi:isolate}
"""

LOGO_IMG = "logo.png"


def icon(name, cls="i"):
    p = os.path.join(ICONS, f"{name}.svg")
    if not os.path.exists(p):
        raise SystemExit(f"missing icon {name}")
    svg = open(p).read()
    svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S).strip()
    svg = re.sub(r'\s(width|height)="\d+"', "", svg, count=2)
    return svg.replace('class="lucide', f'class="{cls} lucide', 1)


def net_svg(seed, box, n=34, link=150, color="46,230,197", op=1.0):
    """A constellation (neural-network look) inside box=(x0, y0, x1, y1)."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    pts = [(rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.random()) for _ in range(n)]
    lines, dots = [], []
    for i, (ax, ay, _) in enumerate(pts):
        for bx, by, _ in pts[i + 1:]:
            d = math.hypot(ax - bx, ay - by)
            if d < link:
                a = (1 - d / link) * 0.34 * op
                lines.append(f'<line x1="{ax:.0f}" y1="{ay:.0f}" x2="{bx:.0f}" y2="{by:.0f}" stroke="rgba({color},{a:.2f})" stroke-width="1.6"/>')
    for x, y, r in pts:
        big = r > 0.82
        rad = 4.2 if big else 2.4
        col = "255,181,71" if r > 0.94 else ("255,255,255" if big else color)
        dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad}" fill="rgba({col},{0.85 * op:.2f})"/>')
        if big:
            dots.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad * 3.2:.1f}" fill="rgba({col},{0.12 * op:.2f})"/>')
    return (f'<svg class="net" width="1080" height="1350" viewBox="0 0 1080 1350" aria-hidden="true">'
            f'{"".join(lines)}{"".join(dots)}</svg>')


def header(lang, pill_icon, pill_text):
    names = ('<div class="names"><span class="n1">AI Academy MENA</span>'
             '<span class="n2">أكاديمية الذكاء الاصطناعي</span></div>')
    return (f'<header><div class="brand"><div class="logo"><img src="{LOGO_IMG}" alt=""></div>{names}</div>'
            f'<div class="pill">{icon(pill_icon)}<span>{pill_text}</span></div></header>')


def footer(left, right):
    return f'<footer><div class="rule"></div><div class="row">{left}{right}</div></footer>'


def frame(lang, body, seed, net_box=None, net_n=34):
    d = "rtl" if lang == "ar" else "ltr"
    net = net_svg(seed, net_box or ((560, 120, 1060, 560) if d == "ltr" else (20, 120, 520, 560)), n=net_n)
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<div id="stage" dir="{d}"><div class="glow1"></div><div class="glow2"></div><div class="grid"></div>{net}'
            f'{body}</div></body></html>')


# ---------------------------------------------------------------- page builders

def path_card(ic, col, title, text, tag, tag_cls=""):
    return (f'<div class="glass" style="display:flex;align-items:center;gap:30px;padding:30px 34px">'
            f'<div class="ring {col}" style="width:104px;height:104px">{icon(ic)}</div>'
            f'<div style="flex:1;min-width:0"><div style="font-size:37px;font-weight:700;line-height:1.15;color:#fff">{title}</div>'
            f'<div style="margin-top:8px;font-size:26px;font-weight:500;line-height:1.38;color:#C9D3E6">{text}</div></div>'
            f'<div class="tag {tag_cls}">{tag}</div></div>')


def page_paths_en():
    cards = "".join([
        path_card("code-xml", "t", "Professional AI Developer",
                  "Full-stack development, machine learning, AI integration and IoT", "340 hours"),
        path_card("briefcase-business", "w", "Workshops for professionals",
                  "Hands-on machine learning, data science and applied AI", "Hands-on", "t"),
        path_card("building-2", "a", "Programs for organizations",
                  "Training tailored to your team, plus AI roadmap and adoption consulting", "Tailored", "t"),
    ])
    body = (header("en", "briefcase-business", "Professional training")
            + '<div style="position:absolute;left:64px;right:64px;top:176px">'
              '<div class="kicker">AI at work</div>'
              '<h1>AI skills for<br><em>professionals</em> and teams</h1>'
              '<p class="sub">Hands-on training, from your first AI app<br>to team-wide adoption.</p></div>'
            + f'<div style="position:absolute;left:64px;right:64px;top:520px;display:flex;flex-direction:column;gap:26px">{cards}</div>'
            + f'<div class="band" style="position:absolute;left:64px;right:64px;top:1090px"><img src="{NABEEH_MARK}" alt="">'
              '<div class="bt">From the team behind Nabeeh: AI agents that have<br>answered <b>130,000+ patient calls</b></div></div>'
            + footer('<span class="site">aiaj.xyz</span>', '<span class="mail">ai.academy.jerusalem@gmail.com</span>'))
    return frame("en", body, seed=11)


def page_builders_en():
    prod = (
        '<div class="glass" style="position:absolute;left:64px;right:64px;top:468px;padding:30px 36px 32px">'
        '<div style="display:flex;align-items:center;justify-content:space-between">'
        f'<div style="display:flex;align-items:center;gap:16px"><img src="{NABEEH_MARK}" alt="" style="width:54px;filter:drop-shadow(0 0 10px rgba(55,230,255,.6))">'
        '<span style="font-size:30px;font-weight:700">Nabeeh</span><span style="font-size:26px;color:#A9B6D3;font-weight:500">AI agents in production</span></div>'
        '<span style="display:flex;align-items:center;gap:10px;font-size:22px;font-weight:700;letter-spacing:.14em;color:#2EE6C5">'
        '<span style="width:14px;height:14px;border-radius:50%;background:#2EE6C5;box-shadow:0 0 14px #2EE6C5"></span>LIVE</span></div>'
        '<div style="display:flex;gap:22px;margin-top:24px">'
        '<div style="flex:1.25;border-radius:24px;border:2px solid rgba(46,230,197,.55);background:rgba(46,230,197,.08);padding:20px 26px">'
        '<div style="font-size:74px;font-weight:700;line-height:1;color:#2EE6C5">130,000+</div>'
        '<div style="margin-top:8px;font-size:27px;font-weight:600;color:#F2F5FA">patient calls answered</div></div>'
        '<div style="flex:1;border-radius:24px;border:2px solid rgba(255,181,71,.7);background:rgba(255,181,71,.08);padding:20px 26px">'
        '<div style="font-size:74px;font-weight:700;line-height:1;color:#FFB547">40%</div>'
        '<div style="margin-top:8px;font-size:27px;font-weight:600;color:#F2F5FA">with no human help</div></div></div></div>')
    rows = [
        ("message-square-code", "AI-powered apps with LLM APIs and RAG"),
        ("brain-circuit", "Machine learning models, trained and deployed"),
        ("layers", "Full-stack web apps with React and Node.js"),
        ("git-branch", "Git, team workflows and cloud deployment"),
    ]
    items = "".join(
        f'<div style="display:flex;align-items:center;gap:22px"><div class="ring {c}" style="width:70px;height:70px">{icon(ic)}</div>'
        f'<span style="font-size:31px;font-weight:600;color:#F2F5FA">{t}</span></div>'
        for (ic, t), c in zip(rows, ("t", "w", "t", "a")))
    body = (header("en", "briefcase-business", "Professional training")
            + '<div style="position:absolute;left:64px;right:64px;top:176px">'
              '<div class="kicker">Learn from builders</div>'
              '<h1>Learn AI from the people<br>who <em>build</em> it</h1></div>'
            + prod
            + '<div style="position:absolute;left:64px;right:64px;top:822px">'
              '<div style="font-size:25px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#A9B6D3">What you build with us</div>'
              f'<div style="display:flex;flex-direction:column;gap:18px;margin-top:22px">{items}</div></div>'
            + footer('<span class="site">aiaj.xyz</span>', '<span class="mail">Founded by Mazin Safadi · 25+ years in software</span>'))
    return frame("en", body, seed=23, net_box=(640, 112, 1060, 222), net_n=16)


# ---------------------------------------------------------------- the developer-program carousel (English)

def stat_box(num, label, col):
    c = "#2EE6C5" if col == "t" else "#FFB547"
    bc = "rgba(46,230,197,.6)" if col == "t" else "rgba(255,181,71,.75)"
    bg = "rgba(46,230,197,.09)" if col == "t" else "rgba(255,181,71,.09)"
    return (f'<div style="flex:1;border-radius:28px;border:2px solid {bc};background:{bg};padding:22px 10px 22px;text-align:center">'
            f'<div style="font-size:100px;font-weight:700;line-height:1;color:{c}">{num}</div>'
            f'<div style="margin-top:12px;font-size:29px;font-weight:600;color:#F2F5FA">{label}</div></div>')


def code_panel(top, lines):
    rows = "".join(f'<div>{ln}</div>' for ln in lines)
    return (f'<div class="glass" style="position:absolute;left:64px;right:64px;top:{top}px;padding:22px 30px 26px">'
            '<div style="display:flex;gap:10px;margin-bottom:16px"><span style="width:16px;height:16px;border-radius:50%;background:#FF6B6B"></span>'
            '<span style="width:16px;height:16px;border-radius:50%;background:#FFB547"></span><span style="width:16px;height:16px;border-radius:50%;background:#2EE6C5"></span></div>'
            f'<div class="mono" style="font-size:28px;line-height:1.6;color:#C9D3E6">{rows}</div></div>')


def phase_head(num, hours, title, note):
    return ('<div style="position:absolute;left:64px;right:64px;top:176px">'
            '<div style="display:flex;align-items:center;gap:18px">'
            f'<span class="kicker">Phase {num}</span><span class="tag">{hours} hours</span></div>'
            f'<h1 style="font-size:74px">{title}</h1>'
            f'<p class="sub">{note}</p></div>')


def chips(items, top):
    cs = "".join(f'<span class="chip{" am" if i % 3 == 2 else ""}" style="font-size:31px;padding:15px 28px">{t}</span>' for i, t in enumerate(items))
    return f'<div style="position:absolute;left:64px;right:64px;top:{top}px;display:flex;flex-wrap:wrap;gap:18px">{cs}</div>'


def outcome(top, ic, label, text):
    return (f'<div class="glass" style="position:absolute;left:64px;right:64px;top:{top}px;display:flex;align-items:center;gap:26px;padding:28px 32px">'
            f'<div class="ring a" style="width:96px;height:96px">{icon(ic)}</div>'
            f'<div><div style="font-size:24px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#FFB547">{label}</div>'
            f'<div style="margin-top:6px;font-size:36px;font-weight:700;line-height:1.25;color:#fff">{text}</div></div></div>')


def swipe_footer():
    return footer('<span class="site">aiaj.xyz</span>', f'<span class="swipe">Swipe {icon("chevrons-right")}</span>')


DEV_TAG = ("graduation-cap", "Professional training")


def dev_pages():
    p1 = (header("en", *DEV_TAG)
          + '<div style="position:absolute;left:64px;right:64px;top:176px">'
            '<div class="kicker">Career program</div>'
            '<h1 style="font-size:84px">Professional<br><em>AI Developer</em></h1>'
            '<p class="sub">Built on the workflows and tools used<br>in leading technology companies</p></div>'
          + '<div style="position:absolute;left:64px;right:64px;top:600px;display:flex;gap:22px">'
          + stat_box("340", "training hours", "t") + stat_box("14", "weeks", "a") + stat_box("4", "phases", "t") + '</div>'
          + code_panel(890, ['<span style="color:#7AA7FF">const</span> reply = <span style="color:#7AA7FF">await</span> ai.chat(prompt)',
                             'model.fit(X_train, y_train)',
                             '<span style="color:#2EE6C5">git push</span> origin main'])
          + swipe_footer())
    p2 = (header("en", *DEV_TAG)
          + phase_head("1", "140", "Foundation and<br>full-stack development", "Optional for people with solid programming skills")
          + chips(["Python", "JavaScript", "React", "Node.js", "Databases", "Git &amp; GitHub",
                   "REST APIs", "Authentication &amp; security", "Cloud deployment"], 560)
          + outcome(960, "rocket", "Ends with", "A full-stack web app,<br>built and deployed")
          + swipe_footer())
    p3 = (header("en", *DEV_TAG)
          + phase_head("2", "120", "Machine learning and<br>AI integration", "The core of the program, for every participant")
          + chips(["LLM APIs", "Prompt engineering", "RAG", "LangChain", "Machine learning", "Deep learning",
                   "Data analysis", "AI-powered apps"], 560)
          + outcome(960, "brain-circuit", "You build", "AI-powered apps and<br>machine learning models")
          + swipe_footer())

    def half(top, num, hours, title, items, ic, col):
        cs = "".join(f'<span class="chip{" am" if col == "a" else ""}" style="font-size:27px">{t}</span>' for t in items)
        return (f'<div class="glass" style="position:absolute;left:64px;right:64px;top:{top}px;padding:30px 34px">'
                f'<div style="display:flex;align-items:center;gap:24px"><div class="ring {col}" style="width:96px;height:96px">{icon(ic)}</div>'
                f'<div><div style="display:flex;align-items:center;gap:14px"><span class="kicker" style="font-size:23px">Phase {num}</span>'
                f'<span class="tag" style="font-size:22px">{hours} hours</span></div>'
                f'<div style="margin-top:8px;font-size:42px;font-weight:700;line-height:1.15;color:#fff">{title}</div></div></div>'
                f'<div style="display:flex;flex-wrap:wrap;gap:14px;margin-top:24px">{cs}</div></div>')

    p4 = (header("en", *DEV_TAG)
          + '<div style="position:absolute;left:64px;right:64px;top:176px"><div class="kicker">From lab to portfolio</div>'
            '<h1 style="font-size:74px">Phases 3 and 4</h1></div>'
          + half(400, "3", "50", "IoT and smart systems",
                 ["Arduino", "Sensors", "Smart cities", "Renewable energy"], "radio-tower", "t")
          + half(730, "4", "30", "Integration and career readiness",
                 ["Capstone project", "Portfolio", "Project presentations", "Job readiness"], "award", "a")
          + swipe_footer())

    def li(ic, col, t):
        return (f'<div style="display:flex;align-items:center;gap:22px"><div class="ring {col}" style="width:68px;height:68px">{icon(ic)}</div>'
                f'<span style="font-size:31px;font-weight:600;line-height:1.3;color:#F2F5FA">{t}</span></div>')

    clock = "calendar-clock" if os.path.exists(os.path.join(ICONS, "calendar-clock.svg")) else "clock"
    who = "".join([
        li("graduation-cap", "t", "School and university graduates who want<br>a career in technology"),
        li("check", "t", "Basic computer skills are enough;<br>coding experience helps"),
        li("globe", "w", "Reading technical documentation in English"),
        li(clock, "a", "25–30 hours a week for 14 weeks"),
    ])
    builds = ["Full-stack web apps", "Machine learning models", "AI-powered apps", "IoT projects", "A portfolio for job applications"]
    p5 = (header("en", *DEV_TAG)
          + '<div style="position:absolute;left:64px;right:64px;top:176px"><div class="kicker">Who it is for</div>'
            '<h1 style="font-size:74px">From first code to a<br><em>portfolio</em> of real projects</h1></div>'
          + f'<div style="position:absolute;left:64px;right:64px;top:440px;display:flex;flex-direction:column;gap:22px">{who}</div>'
          + '<div class="glass" style="position:absolute;left:64px;right:64px;top:900px;padding:26px 32px">'
            '<div style="font-size:24px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#FFB547">What you build</div>'
            '<div style="display:flex;flex-wrap:wrap;gap:14px;margin-top:18px">'
          + "".join(f'<span class="chip{" am" if i % 2 else ""}" style="font-size:27px">{t}</span>' for i, t in enumerate(builds))
          + '</div></div>'
          + swipe_footer())

    p6 = (header("en", *DEV_TAG)
          + '<div style="position:absolute;left:64px;right:64px;top:196px;display:flex;flex-direction:column;align-items:center;text-align:center">'
            f'<div class="logo" style="width:200px;height:200px;border-radius:52px"><img src="{LOGO_IMG}" alt=""></div>'
            '<div class="kicker" style="margin-top:44px;font-size:21px">For individuals, organizations and training centers</div>'
            '<h1 style="font-size:84px">Professional<br><em>AI Developer</em></h1>'
            '<p class="sub">For details, how to join, or to run<br>the program for your organization</p></div>'
          + '<div style="position:absolute;left:130px;right:130px;top:1000px;display:flex;flex-direction:column;gap:16px">'
          + "".join(f'<div class="glass" style="display:flex;align-items:center;justify-content:center;gap:18px;padding:18px 24px;border-radius:24px">'
                    f'<span style="width:40px;height:40px;color:#2EE6C5;display:block">{icon(ic)}</span>'
                    f'<span style="font-size:33px;font-weight:700">{t}</span></div>'
                    for ic, t in (("mail", "ai.academy.jerusalem@gmail.com"), ("globe", "www.aiaj.xyz")))
          + '</div>'
          + footer('<span class="site">aiaj.xyz</span>', '<span class="mail">AI Academy MENA</span>'))
    boxes = [(600, 110, 1060, 330), (640, 110, 1060, 280), (640, 110, 1060, 280), (560, 110, 1060, 380), (640, 110, 1060, 300), (700, 110, 1060, 360)]
    return [frame("en", p, seed=40 + i, net_box=boxes[i], net_n=22) for i, p in enumerate((p1, p2, p3, p4, p5, p6))]



# ---------------------------------------------------------------- Mon 21 Dec 2026: a portfolio to show (career change angle)

def folio_card(rot, ic, col, title, line, phase, mock):
    return (f'<div class="glass" style="position:relative;height:296px;padding:0;overflow:hidden;transform:rotate({rot}deg)">'
            '<div style="display:flex;align-items:center;gap:9px;height:44px;padding:0 20px;border-bottom:1.5px solid rgba(169,182,211,.22);background:rgba(255,255,255,.03)">'
            '<span style="width:13px;height:13px;border-radius:50%;background:#FF6B6B"></span><span style="width:13px;height:13px;border-radius:50%;background:#FFB547"></span>'
            f'<span style="width:13px;height:13px;border-radius:50%;background:#2EE6C5"></span><span style="margin-left:auto;font-size:19px;font-weight:700;letter-spacing:.12em;color:#A9B6D3">{phase}</span></div>'
            f'<div style="height:124px;position:relative;overflow:hidden;border-bottom:1.5px dashed rgba(169,182,211,.18)">{mock}</div>'
            f'<div style="display:flex;align-items:center;gap:18px;padding:14px 22px">'
            f'<div class="ring {col}" style="width:68px;height:68px">{icon(ic)}</div>'
            f'<div style="min-width:0"><div style="font-size:30px;font-weight:700;line-height:1.15;color:#fff">{title}</div>'
            f'<div style="margin-top:6px;font-size:22px;font-weight:500;line-height:1.3;color:#C9D3E6">{line}</div></div></div></div>')


def page_portfolio_en():
    bar = lambda x, y, w, h, c, o=1: f'<span style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{min(h, 10)}px;background:{c};opacity:{o}"></span>'
    web = (bar(26, 18, 380, 22, "rgba(46,230,197,.35)") + bar(26, 52, 170, 66, "rgba(122,167,255,.30)") + bar(210, 52, 196, 14, "rgba(242,245,250,.45)")
           + bar(210, 76, 150, 14, "rgba(242,245,250,.25)") + bar(210, 100, 120, 18, "rgba(255,181,71,.7)"))
    ai = (f'<span style="position:absolute;left:26px;top:20px;padding:10px 18px;border-radius:16px 16px 16px 4px;background:rgba(242,245,250,.12);font-size:20px;color:#F2F5FA">Summarise this report</span>'
          f'<span style="position:absolute;right:26px;top:72px;display:flex;align-items:center;gap:10px;padding:10px 18px;border-radius:16px 16px 4px 16px;background:rgba(46,230,197,.18);border:1.5px solid rgba(46,230,197,.6);font-size:20px;color:#2EE6C5">'
          f'<span style="width:22px;height:22px;display:block">{icon("sparkles")}</span>Done, 3 key points</span>')
    iot = (f'<span style="position:absolute;left:50%;top:16px;width:90px;height:90px;margin-left:-45px;color:#7FF2DD;display:block">{icon("cpu")}</span>'
           + "".join(f'<span style="position:absolute;left:50%;top:{61 - r}px;width:{2 * r}px;height:{2 * r}px;margin-left:{-r}px;border-radius:50%;border:2px solid rgba(46,230,197,{a})"></span>' for r, a in ((70, .35), (100, .2), (130, .1))))
    cap = (bar(40, 22, 340, 96, "rgba(242,245,250,.06)") + bar(70, 84, 34, 22, "rgba(46,230,197,.75)") + bar(120, 66, 34, 40, "rgba(46,230,197,.75)")
           + bar(170, 48, 34, 58, "rgba(255,181,71,.8)") + bar(220, 34, 34, 72, "rgba(46,230,197,.9)") + bar(290, 40, 70, 12, "rgba(242,245,250,.45)") + bar(290, 62, 56, 12, "rgba(242,245,250,.25)"))
    cards = [
        folio_card(-1.6, "layers", "t", "Full-stack web app", "Built and deployed", "PHASE 1", web),
        folio_card(1.4, "brain-circuit", "w", "AI integration", "LLM APIs, RAG, LangChain", "PHASE 2", ai),
        folio_card(1.2, "cpu", "t", "IoT and smart systems", "Arduino and sensors", "PHASE 3", iot),
        folio_card(-1.4, "presentation", "a", "Capstone project", "Presented, with a portfolio", "PHASE 4", cap),
    ]
    grid = (f'<div style="position:absolute;left:64px;right:64px;top:532px;display:grid;grid-template-columns:1fr 1fr;gap:24px 26px">{"".join(cards)}</div>')
    body = (header("en", "briefcase-business", "Professional training")
            + '<div style="position:absolute;left:64px;right:64px;top:176px">'
              '<div class="kicker">A career in tech</div>'
              '<h1>Start your tech career<br>with a <em>portfolio</em> to show</h1>'
              '<p class="sub">Professional AI Developer: four phases, 340 hours,<br>14 weeks. You finish with a capstone you present.</p></div>'
            + grid
                        + footer('<span class="site">aiaj.xyz</span>', '<span class="mail">Basic computer skills are enough to start</span>'))
    return frame("en", body, seed=31, net_box=(640, 112, 1060, 260), net_n=18)

PAGES = {
    "paths-en": page_paths_en,
    "builders-en": page_builders_en,
    "portfolio-en": page_portfolio_en,
}
DECKS = {
    "developer-en": (dev_pages, "Professional AI Developer · 340 hours"),
}


def shoot(pg, html, path, scale):
    tmp = os.path.join(HERE, f"_pro_{os.getpid()}.html")
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(html)
    try:
        pg.set_viewport_size({"width": 1080, "height": 1350})
        pg.goto("file://" + tmp)
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(150)
        over = pg.evaluate("""() => {
          const s = document.getElementById('stage').getBoundingClientRect(); const bad = [];
          document.querySelectorAll('#stage *').forEach(e => { if (e.closest('svg.net') || e.classList.contains('glow1') || e.classList.contains('glow2') || e.classList.contains('grid')) return;
            const r = e.getBoundingClientRect(); if (!r.width || !r.height) return;
            if (r.left < s.left + 40 || r.right > s.right - 40 || r.bottom > s.bottom - 30) bad.push((e.className && e.className.baseVal === undefined ? e.className : e.tagName) + ' ' + Math.round(r.left) + ',' + Math.round(r.top) + ',' + Math.round(r.right) + ',' + Math.round(r.bottom)); });
          return bad.slice(0, 8); }""")
        png = pg.locator("#stage").screenshot(type="png")
    finally:
        os.remove(tmp)
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.save(path, quality=93)
    return im, over


def main(keys):
    os.makedirs(OUT, exist_ok=True)
    if keys == ["all"]:
        keys = list(PAGES) + list(DECKS)
    with sync_playwright() as p:
        br = p.chromium.launch()
        for key in keys:
            if key in PAGES:
                pg = br.new_page(device_scale_factor=1)
                _, over = shoot(pg, PAGES[key](), os.path.join(OUT, f"pro-{key}.jpg"), 1)
                print(key, "over:", over)
                pg.close()
            elif key in DECKS:
                build, title = DECKS[key]
                pg1 = br.new_page(device_scale_factor=1)
                pg2 = br.new_page(device_scale_factor=2)
                big = []
                for n, html in enumerate(build(), 1):
                    _, over = shoot(pg1, html, os.path.join(OUT, f"pro-{key}-{n:02d}.jpg"), 1)
                    hi, _ = shoot(pg2, html, os.path.join(OUT, f"_hi-{key}-{n:02d}.jpg"), 2)
                    buf = io.BytesIO()
                    hi.save(buf, "JPEG", quality=90)
                    big.append(buf.getvalue())
                    os.remove(os.path.join(OUT, f"_hi-{key}-{n:02d}.jpg"))
                    print(key, n, "over:", over)
                layout = img2pdf.get_layout_fun((img2pdf.mm_to_pt(1080 / 96 * 25.4 / 1), img2pdf.mm_to_pt(1350 / 96 * 25.4 / 1)))
                pdf = img2pdf.convert(big, layout_fun=layout, title=title, author="AI Academy MENA")
                with open(os.path.join(OUT, f"pro-{key}.pdf"), "wb") as fh:
                    fh.write(pdf)
                print(key, "pdf pages:", len(big))
                pg1.close()
                pg2.close()
            else:
                raise SystemExit(f"unknown key {key}")
        br.close()


if __name__ == "__main__":
    main(sys.argv[1:] or ["all"])
