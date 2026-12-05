#!/usr/bin/env python3
"""Daily Facebook reels for AI Academy MENA (Arabic, 1080x1920, 13 s, with music).

usage: reel.py KEY [--stills]     # render one reel to out/reel-KEY.mp4 (or only stills to check)
       reel.py all
A reel is a real program photo from academy/photos/ (every face already blurred), slowly zooming,
with an AI detection frame on one object, a hologram, Arabic hook text, three chips and an end card
with the contact line. Filmed with tools/nabeeh-post/film.py; music from reel_audio.py.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(HERE, "../../academy/photos")
FILM = os.path.join(HERE, "../nabeeh-post/film.py")

K = "من داخل برامجنا في المدارس"
REELS = {
    "lego-tablet": dict(photo="lego-wedo-tablet", obj=1, focus=[0.55, 0.55], holo="bot", h1="من القطع<br>إلى الروبوت",
                        chips=[("blocks", "ليغو WeDo"), ("tablet", "دليل البناء"), ("code-xml", "برمجة")]),
    "robot-girl": dict(photo="girl-wedo-robot-1", obj=0, focus=[0.56, 0.47], holo="sparkles", holo_dx=260, h1="روبوتي الأول",
                       chips=[("bot", "بناء"), ("code-xml", "برمجة"), ("sparkles", "فخر")]),
    "sound-hands": dict(photo="hands-sound-kit", obj=0, focus=[0.45, 0.5], holo="audio-waveform", h1="أيادٍ صغيرة<br>ودارات حقيقية",
                        chips=[("zap", "دارات"), ("audio-waveform", "مستشعر صوت"), ("book-open", "دليل البناء")]),
    "team-light": dict(photo="group-circuit-board", obj=0, focus=[0.46, 0.56], holo="sun", show_holo=False, h1="فريق واحد<br>ودارة واحدة",
                       chips=[("users", "عمل جماعي"), ("sun", "مستشعر ضوء"), ("zap", "إلكترونيات")]),
    "tablet-robot": dict(photo="girls-wedo-robot-tablet", obj=0, focus=[0.42, 0.62], holo="bot", show_holo=False, h1="نتعلّم من الشاشة<br>ونبني باليد",
                         chips=[("tablet", "دليل رقمي"), ("bot", "روبوت ليغو"), ("code-xml", "برمجة")]),
    "electronics-boys": dict(photo="boys-electronics-table", obj=0, focus=[0.3, 0.5], holo="cpu", h1="الإلكترونيات<br>بين أيديهم",
                             chips=[("cpu", "حقائب إلكترونيات"), ("radar", "مستشعرات"), ("users", "فريق")]),
    "lego-bins": dict(photo="lego-wedo-bins", obj=0, focus=[0.62, 0.62], holo="puzzle", h1="كل روبوت<br>يبدأ بقطعة",
                      chips=[("blocks", "ليغو WeDo"), ("lightbulb", "أفكار"), ("bot", "روبوتات")]),
}


def page(key):
    r = REELS[key]
    meta = json.load(open(os.path.join(PHOTOS, r["photo"] + ".json")))
    o = meta["objects"][r["obj"]]
    chips = "".join(f'<span class="chip{" am" if i == 1 else ""}">{{{{icon:{ic}}}}}<span>{tx}</span></span>'
                    for i, (ic, tx) in enumerate(r["chips"]))
    label = o["ar"].replace("WeDo 2.0", '<span class="lat">WeDo 2.0</span>')
    data = json.dumps(dict(box=o["box"], focus=r["focus"], holo=r.get("show_holo", True), holo_dx=r.get("holo_dx", 0)))
    h = open(os.path.join(HERE, "reel_template.html"), encoding="utf-8").read()
    for k, v in (("{{PHOTO}}", r["photo"]), ("{{HOLO}}", r["holo"]), ("{{OBJICON}}", o["icon"]), ("{{OBJLABEL}}", label),
                 ("{{KICKER}}", r.get("kicker", K)), ("{{H1}}", r["h1"].replace("WeDo", '<span class="lat">WeDo</span>')),
                 ("{{CHIPS}}", chips.replace("WeDo", '<span class="lat">WeDo</span>')), ("{{DATA}}", data)):
        h = h.replace(k, v)
    out = os.path.join(HERE, f"reel_{key}.html")
    open(out, "w", encoding="utf-8").write(h)
    return out


def main():
    key = sys.argv[1]
    keys = list(REELS) if key == "all" else [key]
    bed = os.path.join(HERE, "out/reel-bed.wav")
    if not os.path.isfile(bed):
        subprocess.run([sys.executable, os.path.join(HERE, "reel_audio.py"), bed], check=True)
    for k in keys:
        pg = page(k)
        if "--stills" in sys.argv:
            subprocess.run([sys.executable, FILM, "stills", pg, os.path.join(HERE, f"out/reel_{k}_stills"), "0.0,3.0,6.5,11.5"], check=True)
            continue
        d = os.path.join(HERE, f"out/reel_{k}")
        subprocess.run([sys.executable, FILM, "capture", pg, d], check=True)
        subprocess.run([sys.executable, FILM, "join", d, bed, os.path.join(HERE, f"out/reel-{k}.mp4")], check=True)


if __name__ == "__main__":
    main()
