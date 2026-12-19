#!/usr/bin/env python3
"""«من الصفر إلى البطل» — "my first ..." episodes: first robot, first smart farm, first smart house, first smart school...
One 22-second 1080x1920 Arabic video a day for the AI Academy Facebook page.

usage: first.py EP [--stills]   # EP = episode number or "all"; writes out/first-epN.mp4 (music: hero_audio.py)
Cards per episode: a real program photo (faces already blurred), an animated illustration of the project being built
(scenes.js, stage "build"), a block-code card, then the finished project running (stage "hero") or a hero photo.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.join(HERE, "../nabeeh-post/film.py")
COLORS = ["#2EE6C5", "#FFB547", "#FF6FAE"]
BADGES = ["puzzle", "zap", "rocket"]
BLK = {"event": "#E6A700", "control": "#FF9F1C", "sense": "#3FA3CC", "act": "#4C97FF", "op": "#47B347"}


def code(*lines, hot=(2,)):
    return dict(type="code", lines=[dict(t=t, c=BLK[c], i=i) for (t, c, i) in lines], hot=list(hot))


EPISODES = {
    1: dict(icon="bot", t1="روبوتي", t2="الأول!",
            levels=[dict(type="photo", photo="lego-wedo-bins", focus=[0.64, 0.62], zoom=1.3, tilt=-3, icon="blocks", text="نتعرّف على القطع"),
                    dict(type="photo", photo="lego-wedo-tablet", focus=[0.6, 0.42], zoom=1.6, tilt=2, icon="tablet", text="نتبع دليل البناء"),
                    dict(type="photo", photo="girls-wedo-robot-tablet", focus=[0.37, 0.66], zoom=2.4, tilt=-2, icon="code-xml", text="نبرمج الروبوت")],
            hero=dict(type="photo", photo="girl-wedo-robot-1", focus=[0.6, 0.47], zoom=1.9), line="روبوتي الأول!", sub="من قطع متفرّقة إلى روبوت كامل"),
    2: dict(icon="sprout", t1="مزرعتي الذكية", t2="الأولى!",
            levels=[dict(type="photo", photo="circuit-light-sensor", focus=[0.4, 0.45], zoom=1.2, tilt=-3, icon="cpu", text="نتعرّف على المستشعرات"),
                    dict(type="scene", scene="farm", tilt=2, icon="sprout", text="نزرع ونضيف مستشعر الرطوبة"),
                    dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("إذا رطوبة التربة أقل من 30", "sense", 1),
                              ("شغّل مضخة الماء", "act", 2), ("وإلا", "control", 1), ("أطفئ المضخة", "act", 2), hot=(2, 3)),
                         tilt=-2, icon="code-xml", text="نبرمج الري التلقائي")],
            hero=dict(type="scene", scene="farm"), line="مزرعتي الذكية الأولى!", sub="تسقي نفسها حين تجفّ التربة"),
    3: dict(icon="house", t1="بيتي الذكي", t2="الأول!",
            levels=[dict(type="photo", photo="girls-circuit-board", focus=[0.58, 0.71], zoom=1.7, tilt=-3, icon="sun", text="نجرّب مستشعر الضوء"),
                    dict(type="scene", scene="house", tilt=2, icon="house", text="نضع المستشعر على السطح"),
                    dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("إذا الضوء أقل من 20", "sense", 1),
                              ("أضئ المصابيح", "act", 2), ("وإلا", "control", 1), ("أطفئ المصابيح", "act", 2), hot=(2, 3)),
                         tilt=-2, icon="code-xml", text="نبرمج الإضاءة الذكية")],
            hero=dict(type="scene", scene="house"), line="بيتي الذكي الأول!", sub="يضيء وحده حين يحلّ الظلام"),
    4: dict(icon="school", t1="مدرستي الذكية", t2="الأولى!",
            levels=[dict(type="photo", photo="lab-wide-electronics", focus=[0.58, 0.53], zoom=1.5, tilt=-3, icon="users", text="نخطّط مع الفريق"),
                    dict(type="scene", scene="school", tilt=2, icon="thermometer", text="نركّب مستشعر الحرارة"),
                    dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("إذا الحرارة أعلى من 28", "sense", 1),
                              ("شغّل المروحة", "act", 2), ("إذا الساعة 8:00", "sense", 1), ("اقرع الجرس", "act", 2), hot=(2, 3)),
                         tilt=-2, icon="code-xml", text="نبرمج المروحة والجرس")],
            hero=dict(type="scene", scene="school"), line="مدرستي الذكية الأولى!", sub="مروحة وجرس يعملان وحدهما"),
    5: dict(icon="traffic-cone", t1="مدينتي الذكية", t2="الأولى!",
            levels=[dict(type="photo", photo="girls-snap-circuit-table", focus=[0.55, 0.55], zoom=1.7, tilt=-3, icon="cable", text="نصل الدارة"),
                    dict(type="scene", scene="city", tilt=2, icon="traffic-cone", text="نبني إشارة المرور"),
                    dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("أخضر لمدة 10 ثوانٍ", "act", 1),
                              ("أصفر لمدة 3 ثوانٍ", "act", 1), ("أحمر لمدة 10 ثوانٍ", "act", 1), hot=(2, 3, 4)),
                         tilt=-2, icon="code-xml", text="نبرمج الألوان والتوقيت")],
            hero=dict(type="scene", scene="city"), line="مدينتي الذكية الأولى!", sub="إشارة مرور تعمل وحدها"),
    6: dict(icon="cloud-sun", t1="محطة الطقس", t2="الأولى!",
            levels=[dict(type="photo", photo="group-circuit-board", focus=[0.46, 0.55], zoom=1.6, tilt=-3, icon="gauge", text="نقيس بالمستشعرات"),
                    dict(type="scene", scene="weather", tilt=2, icon="cloud-sun", text="نركّب محطة الطقس"),
                    dict(code(("عند الضغط على ▶", "event", 0), ("كرّر كل دقيقة", "control", 0), ("اقرأ الحرارة", "sense", 1),
                              ("اقرأ سرعة الرياح", "sense", 1), ("اعرض القراءات على الشاشة", "act", 1), hot=(2, 3, 4)),
                         tilt=-2, icon="code-xml", text="نبرمج القراءات")],
            hero=dict(type="scene", scene="weather"), line="محطة الطقس الأولى!", sub="تقيس الحرارة والرياح وتعرضها"),
    7: dict(icon="car", t1="سيارتي الذكية", t2="الأولى!",
            levels=[dict(type="photo", photo="boys-rangefinder-robot", focus=[0.52, 0.67], zoom=2.2, tilt=-3, icon="radar", text="نتعرّف على مستشعر المسافة"),
                    dict(type="scene", scene="car", tilt=2, icon="car", text="نركّب المستشعر في المقدّمة"),
                    dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("إذا المسافة أقل من 20 سم", "sense", 1),
                              ("توقّف", "act", 2), ("وإلا", "control", 1), ("تقدّم إلى الأمام", "act", 2), hot=(2, 3)),
                         tilt=-2, icon="code-xml", text="نبرمج: توقّف قبل العائق")],
            hero=dict(type="scene", scene="car"), line="سيارتي الذكية الأولى!", sub="تتوقّف وحدها قبل العائق"),
    # week of 13-19 Dec 2026
    8: dict(icon="trash-2", t1="سلّتي الذكية", t2="الأولى!",
            levels=[dict(type="photo", photo="boys-electronics-table", focus=[0.5, 0.61], zoom=2.6, tilt=-3, icon="radar", text="نجرّب مستشعر الاقتراب"),
                    dict(type="scene", scene="bin", tilt=2, icon="trash-2", text="نركّب المستشعر على الغطاء"),
                    dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("إذا المسافة أقل من 15 سم", "sense", 1),
                              ("افتح الغطاء", "act", 2), ("انتظر 3 ثوانٍ", "control", 2), ("أغلق الغطاء", "act", 2), hot=(2, 3)),
                         tilt=-2, icon="code-xml", text="نبرمج: افتح حين تقترب اليد")],
            hero=dict(type="scene", scene="bin"), line="سلّتي الذكية الأولى!", sub="تفتح وحدها حين تقترب اليد"),
    9: dict(icon="square-parking", t1="موقفي الذكي", t2="الأول!",
            levels=[dict(type="photo", photo="lego-wedo-table", focus=[0.42, 0.60], zoom=1.9, tilt=-3, icon="blocks", text="نبني النموذج قطعةً قطعة"),
                    dict(type="scene", scene="parking", tilt=2, icon="square-parking", text="مستشعر فوق كل موقف"),
                    dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("عُدّ المواقف الفارغة", "sense", 1),
                              ("اعرض العدد على اللوحة", "act", 1), ("إذا العدد يساوي 0", "sense", 1), ("اكتب: الموقف ممتلئ", "act", 2), hot=(2, 3)),
                         tilt=-2, icon="code-xml", text="نبرمج العدّاد")],
            hero=dict(type="scene", scene="parking"), line="موقفي الذكي الأول!", sub="يعدّ الأماكن الفارغة وحده"),
    10: dict(icon="cat", t1="وعاء قطّتي", t2="الذكي الأول!",
             levels=[dict(type="photo", photo="lego-wedo-tablet", focus=[0.35, 0.65], zoom=1.7, tilt=-3, icon="cog", text="نركّب المحرّك والتروس"),
                     dict(type="scene", scene="feeder", tilt=2, icon="cat", text="نجهّز خزّان الطعام"),
                     dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("إذا الساعة 8:00 أو 18:00", "sense", 1),
                               ("أدِر المحرّك نصف دورة", "act", 2), ("شغّل نغمة الطعام", "act", 2), hot=(2, 3)),
                          tilt=-2, icon="code-xml", text="نبرمج مواعيد الطعام")],
             hero=dict(type="scene", scene="feeder"), line="وعاء قطّتي الذكي الأول!", sub="يقدّم لها الطعام في موعده"),
    11: dict(icon="recycle", t1="فرّازتي الذكية", t2="الأولى!",
             levels=[dict(type="photo", photo="hands-sound-kit", focus=[0.45, 0.48], zoom=1.6, tilt=-3, icon="cable", text="نتدرّب على توصيل المستشعرات"),
                     dict(type="scene", scene="sorter", tilt=2, icon="palette", text="نركّب مستشعر الألوان"),
                     dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("اقرأ لون القطعة", "sense", 1),
                               ("أزرق ← صندوق البلاستيك", "act", 2), ("أخضر ← صندوق الزجاج", "act", 2), ("أصفر ← صندوق المعادن", "act", 2), hot=(2, 3, 4, 5)),
                          tilt=-2, icon="code-xml", text="نبرمج الفرز حسب اللون")],
             hero=dict(type="scene", scene="sorter"), line="فرّازتي الذكية الأولى!", sub="تفرز القطع حسب لونها وحدها"),
    12: dict(icon="solar-panel", t1="لوحي الشمسي", t2="الأول!",
             levels=[dict(type="photo", photo="circuit-light-sensor", focus=[0.24, 0.42], zoom=1.8, tilt=-3, icon="sun", text="نقيس شدّة الضوء"),
                     dict(type="scene", scene="solar", tilt=2, icon="solar-panel", text="نضع مستشعرين على اللوح"),
                     dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("إذا ضوء اليمين أقوى", "sense", 1),
                               ("أدِر اللوح يميناً", "act", 2), ("وإلا", "control", 1), ("أدِر اللوح يساراً", "act", 2), hot=(2, 3)),
                          tilt=-2, icon="code-xml", text="نبرمج: اتبع الضوء")],
             hero=dict(type="scene", scene="solar"), line="لوحي الشمسي الأول!", sub="يلتفت نحو الشمس وحده"),
    # week of 20-26 Dec 2026
    13: dict(icon="thermometer-sun", t1="دفيئتي الذكية", t2="الأولى!",
             levels=[dict(type="photo", photo="girls-sound-kit-build", focus=[0.44, 0.60], zoom=1.8, tilt=-3, icon="cable", text="نوصل الدارة خطوةً خطوة"),
                     dict(type="scene", scene="greenhouse", tilt=2, icon="thermometer", text="نركّب مستشعر الحرارة"),
                     dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("إذا الحرارة أعلى من 30", "sense", 1),
                               ("افتح النافذة", "act", 2), ("شغّل المروحة", "act", 2), ("وإلا أغلق النافذة", "control", 1), hot=(2, 3, 4)),
                          tilt=-2, icon="code-xml", text="نبرمج النافذة والمروحة")],
             hero=dict(type="scene", scene="greenhouse"), line="دفيئتي الذكية الأولى!", sub="تبرّد نفسها حين يشتدّ الحر"),
    14: dict(icon="door-open", t1="بابي الذكي", t2="الأول!",
             levels=[dict(type="photo", photo="lab-wide-lego", focus=[0.52, 0.60], zoom=1.8, tilt=-3, icon="blocks", text="نختار القطع ونبدأ البناء"),
                     dict(type="scene", scene="door", tilt=2, icon="id-card", text="نركّب قارئ البطاقات"),
                     dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("إذا قُرئت البطاقة الصحيحة", "sense", 1),
                               ("افتح الباب", "act", 2), ("انتظر 3 ثوانٍ", "control", 2), ("أغلق الباب", "act", 2), hot=(2, 3)),
                          tilt=-2, icon="code-xml", text="نبرمج: افتح للبطاقة الصحيحة")],
             hero=dict(type="scene", scene="door"), line="بابي الذكي الأول!", sub="يفتح للبطاقة الصحيحة فقط"),
    15: dict(icon="siren", t1="إنذار الفيضان", t2="الأول!",
             levels=[dict(type="photo", photo="girls-sound-kit-show", focus=[0.60, 0.68], zoom=2.0, tilt=-3, icon="volume-2", text="نجرّب الصوت في الدارة"),
                     dict(type="scene", scene="flood", tilt=2, icon="waves", text="نركّب مستشعر الماء"),
                     dict(code(("عند الضغط على ▶", "event", 0), ("كرّر دائماً", "control", 0), ("إذا الماء عند الخط الأحمر", "sense", 1),
                               ("شغّل صفّارة الإنذار", "act", 2), ("أضئ الضوء الأحمر", "act", 2), ("أرسل رسالة تحذير", "act", 2), hot=(2, 3)),
                          tilt=-2, icon="code-xml", text="نبرمج الإنذار")],
             hero=dict(type="scene", scene="flood"), line="إنذار الفيضان الأول!", sub="ينبّه الجميع حين يرتفع الماء"),
    16: dict(icon="drone", t1="طائرتي المسيّرة", t2="الأولى!",
             levels=[dict(type="photo", photo="girls-wedo-robot-tablet", focus=[0.80, 0.76], zoom=2.0, tilt=-3, icon="tablet", text="نبرمج على الجهاز اللوحي"),
                     dict(type="scene", scene="drone", tilt=2, icon="route", text="نرسم مسار الرحلة"),
                     dict(code(("عند الضغط على ▶", "event", 0), ("أقلع إلى ارتفاع 3 أمتار", "act", 0), ("طِر إلى البيت الأزرق", "act", 0),
                               ("أنزل الطرد", "act", 0), ("عُد إلى القاعدة", "act", 0), ("اهبط", "act", 0), hot=(1, 2, 3)),
                          tilt=-2, icon="code-xml", text="نبرمج الرحلة خطوةً خطوة")],
             hero=dict(type="scene", scene="drone"), line="طائرتي المسيّرة الأولى!", sub="توصل الطرد وتعود وحدها"),
    17: dict(icon="pen-tool", t1="روبوتي الرسّام", t2="الأول!",
             levels=[dict(type="photo", photo="girl-wedo-robot-2", focus=[0.35, 0.44], zoom=2.0, tilt=-3, icon="bot", text="نتعرّف على روبوتنا"),
                     dict(type="scene", scene="draw", tilt=2, icon="pencil", text="نثبّت القلم في الوسط"),
                     dict(code(("عند الضغط على ▶", "event", 0), ("أنزل القلم", "act", 0), ("كرّر 5 مرات", "control", 0),
                               ("تقدّم 20 خطوة", "act", 1), ("استدر يميناً 144°", "act", 1), ("ارفع القلم", "act", 0), hot=(2, 3, 4)),
                          tilt=-2, icon="code-xml", text="نبرمج: كرّر 5 مرات")],
             hero=dict(type="scene", scene="draw"), line="روبوتي الرسّام الأول!", sub="يرسم نجمة بخمس خطوات مكرّرة"),
}


def page(n):
    e = EPISODES[n]
    cards = []
    for i, L in enumerate(e["levels"]):
        if L["type"] == "photo":
            inner, cls = f'<div class="ph"><img src="../../academy/photos/{L["photo"]}.jpg" alt=""></div>', "card"
        elif L["type"] == "scene":
            inner, cls = '<svg class="scene" viewBox="0 0 876 736"></svg>', "card"
        else:
            blocks = "".join(f'<div class="blk{" hat" if k == 0 else ""}" style="background:{b["c"]};margin-right:{b["i"] * 58}px">{b["t"]}</div>'
                             for k, b in enumerate(L["lines"]))
            inner = f'<div class="bar"><span class="nm">برنامجنا</span><span class="run">{{{{icon:play}}}}تشغيل</span></div><div class="blocks">{blocks}</div>'
            cls = "card code"
        cards.append(f'<div class="{cls}">{inner}</div>'
                     f'<div class="sticker"><div><span class="n">{{{{icon:{L["icon"]}}}}}</span><span>{L["text"]}</span></div></div>'
                     f'<div class="badge" style="left:{40 if i % 2 == 0 else 890}px;top:560px;background:{COLORS[i]}">{{{{icon:{BADGES[i]}}}}}</div>')
    H = e["hero"]
    if H["type"] == "photo":
        herobox = f'<div class="ring"><div class="ph"><img src="../../academy/photos/{H["photo"]}.jpg" alt=""></div></div>'
        herovars = ""
    else:
        herobox = '<div class="bigcard"><svg viewBox="0 0 876 736"></svg></div>'
        herovars = "--shy:1230px;--liy:1440px;--suy:1545px"
    levels = []
    for L in e["levels"]:
        d = dict(type=L["type"], tilt=L["tilt"])
        if L["type"] == "photo": d.update(focus=L["focus"], zoom=L["zoom"])
        if L["type"] == "scene": d.update(scene=L["scene"])
        if L["type"] == "code": d.update(lines=L["lines"], hot=L["hot"])
        levels.append(d)
    data = dict(levels=levels, hero={k: v for k, v in H.items() if k != "photo"})
    h = open(os.path.join(HERE, "first_template.html"), encoding="utf-8").read()
    for k, v in (("{{EPICON}}", e["icon"]), ("{{EPTAG}}", f"من الصفر إلى البطل · الحلقة {n}"), ("{{T1}}", e["t1"]), ("{{T2}}", e["t2"]),
                 ("{{CARDS}}", "".join(cards)), ("{{HEROBOX}}", herobox), ("{{HEROVARS}}", herovars),
                 ("{{HEROLINE}}", e["line"]), ("{{HEROSUB}}", e["sub"]), ("{{DATA}}", json.dumps(data, ensure_ascii=False))):
        h = h.replace(k, v)
    out = os.path.join(HERE, f"first_ep{n}.html")
    open(out, "w", encoding="utf-8").write(h)
    return out


def main():
    arg = sys.argv[1]
    eps = list(EPISODES) if arg == "all" else [int(x) for x in arg.split(",")]
    bed = os.path.join(HERE, "out/hero-bed.wav")
    if not os.path.isfile(bed):
        subprocess.run([sys.executable, os.path.join(HERE, "hero_audio.py"), bed], check=True)
    for n in eps:
        pg = page(n)
        if "--stills" in sys.argv:
            subprocess.run([sys.executable, FILM, "stills", pg, os.path.join(HERE, f"out/first_ep{n}_stills"),
                            os.environ.get("STILLS", "0.0,4.6,8.2,11.8,16.4,20.5")], check=True)
            continue
        d = os.path.join(HERE, f"out/first_ep{n}")
        subprocess.run([sys.executable, FILM, "capture", pg, d], check=True)
        subprocess.run([sys.executable, FILM, "join", d, bed, os.path.join(HERE, f"out/first-ep{n}.mp4")], check=True)


if __name__ == "__main__":
    main()
