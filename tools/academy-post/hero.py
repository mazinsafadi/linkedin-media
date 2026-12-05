#!/usr/bin/env python3
""""From zero to hero" (من الصفر إلى البطل): daily 22-second kids videos for the AI Academy Facebook page.

usage: hero.py EP [--stills]    # EP is 1..7 (or "all"); writes out/hero-epN.mp4 (1080x1920, music from hero_audio.py)
Each episode is a game-style journey: a level-0 title card, three "level up" cards with real program photos
(from academy/photos/, every face already blurred), a hero moment with confetti, and the contact card.
Filmed with tools/nabeeh-post/film.py.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.join(HERE, "../nabeeh-post/film.py")
COLORS = ["#2EE6C5", "#FFB547", "#FF6FAE"]
BADGES = ["puzzle", "zap", "rocket"]

# levels: (photo, focus [x, y] as photo fractions, zoom, tilt in degrees, sticker icon, sticker text)
EPISODES = {
    1: dict(tag="الحلقة 1 · الروبوتات", icon="bot",
            levels=[("lego-wedo-bins", [0.64, 0.62], 1.3, -3, "blocks", "نتعرّف على القطع"),
                    ("lego-wedo-tablet", [0.6, 0.42], 1.6, 2, "tablet", "نتبع دليل البناء"),
                    ("girls-wedo-robot-tablet", [0.37, 0.66], 2.4, -2, "code-xml", "نبرمج الروبوت")],
            hero=("girl-wedo-robot-1", [0.6, 0.47], 1.9), line="روبوتي الأول!", sub="من قطع متفرّقة إلى روبوت كامل"),
    2: dict(tag="الحلقة 2 · الدارات الكهربائية", icon="zap",
            levels=[("boys-electronics-table", [0.22, 0.45], 1.6, -3, "package", "نفتح حقيبة الإلكترونيات"),
                    ("girls-snap-circuit-table", [0.55, 0.55], 1.7, 2, "cable", "نصل القطع"),
                    ("circuit-light-sensor", [0.4, 0.45], 1.2, -2, "lightbulb", "الدارة تعمل!")],
            hero=("girls-circuit-board", [0.58, 0.71], 1.8), line="دارتنا تعمل!", sub="أول دارة كهربائية من صنع أيدينا"),
    3: dict(tag="الحلقة 3 · مستشعر الصوت", icon="audio-waveform",
            levels=[("hands-sound-kit", [0.44, 0.5], 1.3, -3, "wrench", "نركّب القطع"),
                    ("girls-sound-kit-build", [0.41, 0.53], 1.9, 2, "cable", "نوصل المستشعر"),
                    ("lab-wide-electronics", [0.58, 0.53], 1.5, -2, "users", "نجرّب مع الفريق")],
            hero=("girls-sound-kit-show", [0.61, 0.62], 2.0), line="الدارة تسمع!", sub="مستشعر صوت من صنع أيدينا"),
    4: dict(tag="الحلقة 4 · مستشعر المسافة", icon="radar",
            levels=[("boys-electronics-table", [0.5, 0.61], 2.4, -3, "bot", "نتعرّف على الروبوت"),
                    ("workshop-robotics", [0.5, 0.6], 1.2, 2, "users", "ورشة الروبوتات"),
                    ("group-table", [0.5, 0.6], 1.2, -2, "wrench", "نجرّب ونعدّل")],
            hero=("boys-rangefinder-robot", [0.52, 0.67], 2.2), line="روبوت يقيس المسافة!", sub="يرسل موجة صوتية ويستقبل صداها"),
    5: dict(tag="الحلقة 5 · البرمجة", icon="code-xml",
            levels=[("class-what-is-ai", [0.5, 0.4], 1.2, -3, "brain", "نتعرّف على الذكاء الاصطناعي"),
                    ("lego-wedo-table", [0.6, 0.45], 1.6, 2, "tablet", "نقرأ الخطوات"),
                    ("girls-wedo-robot-tablet", [0.78, 0.68], 1.5, -2, "code-xml", "نبرمج على الجهاز اللوحي")],
            hero=("girl-wedo-robot-2", [0.32, 0.47], 1.9), line="روبوتي جاهز!", sub="بنيناه ونتعلّم برمجته"),
    6: dict(tag="الحلقة 6 · العمل الجماعي", icon="users",
            levels=[("lab-wide-lego", [0.52, 0.58], 1.4, -3, "blocks", "كل فريق على طاولته"),
                    ("group-table", [0.5, 0.55], 1.3, 2, "lightbulb", "نتبادل الأفكار"),
                    ("lab-wide-electronics", [0.58, 0.53], 1.4, -2, "zap", "نبني معاً")],
            hero=("group-circuit-board", [0.46, 0.55], 1.6), line="فريق من الأبطال!", sub="نتعلّم معاً ونبني معاً"),
    7: dict(tag="الحلقة 7 · رحلة علماء المستقبل", icon="graduation-cap",
            levels=[("class-what-is-ai", [0.5, 0.55], 1.1, -3, "brain", "أول درس في الذكاء الاصطناعي"),
                    ("workshop-robotics", [0.5, 0.55], 1.1, 2, "bot", "نبني الروبوتات"),
                    ("lab-wide-lego", [0.45, 0.55], 1.3, -2, "blocks", "نبني مشاريعنا")],
            hero=("class-certificates", [0.5, 0.6], 1.25), line="شهادة البطل!", sub="وفي اليوم الختامي نعرض مشاريعنا"),
}


def page(n):
    e = EPISODES[n]
    cards = []
    for i, (photo, focus, zoom, tilt, icon, text) in enumerate(e["levels"]):
        cards.append(f'<div class="card"><div class="ph"><img src="../../academy/photos/{photo}.jpg" alt=""></div></div>'
                     f'<div class="sticker"><div><span class="n">{{{{icon:{icon}}}}}</span><span>{text}</span></div></div>'
                     f'<div class="badge" style="left:{40 if i % 2 == 0 else 890}px;top:560px;background:{COLORS[i]}">{{{{icon:{BADGES[i]}}}}}</div>')
    data = dict(levels=[dict(focus=f, zoom=z, tilt=t) for (_, f, z, t, _, _) in e["levels"]],
                hero=dict(focus=e["hero"][1], zoom=e["hero"][2]))
    h = open(os.path.join(HERE, "hero_template.html"), encoding="utf-8").read()
    for k, v in (("{{EPICON}}", e["icon"]), ("{{EPTAG}}", e["tag"]), ("{{CARDS}}", "".join(cards)),
                 ("{{HEROPHOTO}}", e["hero"][0]), ("{{HEROLINE}}", e["line"]), ("{{HEROSUB}}", e["sub"]),
                 ("{{DATA}}", json.dumps(data))):
        h = h.replace(k, v)
    out = os.path.join(HERE, f"hero_ep{n}.html")
    open(out, "w", encoding="utf-8").write(h)
    return out


def main():
    arg = sys.argv[1]
    eps = list(EPISODES) if arg == "all" else [int(arg)]
    bed = os.path.join(HERE, "out/hero-bed.wav")
    if not os.path.isfile(bed):
        subprocess.run([sys.executable, os.path.join(HERE, "hero_audio.py"), bed], check=True)
    for n in eps:
        pg = page(n)
        if "--stills" in sys.argv:
            subprocess.run([sys.executable, FILM, "stills", pg, os.path.join(HERE, f"out/hero_ep{n}_stills"),
                            os.environ.get("STILLS", "0.0,4.6,8.2,11.8,16.4,20.5")], check=True)
            continue
        d = os.path.join(HERE, f"out/hero_ep{n}")
        subprocess.run([sys.executable, FILM, "capture", pg, d], check=True)
        subprocess.run([sys.executable, FILM, "join", d, bed, os.path.join(HERE, f"out/hero-ep{n}.mp4")], check=True)


if __name__ == "__main__":
    main()
