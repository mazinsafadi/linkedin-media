#!/usr/bin/env python3
"""Episodes of «المدرسة في عصر الذكاء الاصطناعي» (School in the age of AI), 30-50 s each, in three sizes.

usage:
  series.py page N FMT                 write epN_FMT.html (FMT: f916 | f45 | f169)
  series.py stills N FMT t1,t2,...     full-size stills for checking ("mid" = the middle of every scene)
  series.py render N FMT [OUT.mp4]     film it, mix score + voice clips, write the MP4
  series.py plan                       print every episode's scenes, words and estimated length
  series.py lines N                    the narration lines of episode N, as the voice reads them
  series.py split N EPISODE.mp3        cut one recording of the whole episode into its scene clips
Scene durations come from the voice clips once they exist (audio/epNN/sNN.mp3); until then they are
estimated from the word count. One caption line = one scene = one voice clip.
Cues ("at", "...At", "cues") may be word indexes or a word of the line (tashkeel ignored, "word#2" = 2nd hit).
"""
import json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]                      # linkedin-media
FILM = HERE.parent.parent / "nabeeh-post" / "film.py"
PHOTOS = ROOT / "academy" / "photos"
AUDIO = ROOT / "academy" / "series-school-ai" / "audio"

TEAL, MINT, AMBER, SKY, INK, MUTED, RED, GREEN = "#2EE6C5", "#7FF2DD", "#FFB547", "#6EC8FF", "#F2F5FA", "#A9B6D3", "#FF6B6B", "#59D98E"
TASHKEEL = re.compile("[ً-ْٰ]")
WPS = 2.15                                  # estimated narration pace, words per second

# Episode 4, line 5 names teacher workshops. Keep False (a line that claims nothing) until Mazin confirms them.
EP4_WORKSHOPS = False


def photo_args(name, frames, chips=(), focus=None):
    meta = json.loads((PHOTOS / f"{name}.json").read_text())
    w, h = meta["size"]
    A = w / h

    def fb(b):  # photo fractions -> fractions of the square frame (object-fit: cover)
        x0, y0, x1, y1 = b
        if A >= 1:
            off = (1 - 1 / A) / 2
            return [(x0 - off) * A, y0, (x1 - off) * A, y1]
        off = (1 - A) / 2
        return [x0, (y0 - off) / A, x1, (y1 - off) / A]
    fr = [dict(f, fbox=[round(v, 4) for v in fb(f["box"])]) for f in frames]
    for f in fr: f.pop("box", None)
    if focus is None:
        focus = [(fr[0]["fbox"][0] + fr[0]["fbox"][2]) / 2, (fr[0]["fbox"][1] + fr[0]["fbox"][3]) / 2] if fr else [.5, .5]
    return {"photo": name, "frames": fr, "chips": list(chips), "focus": [round(v, 4) for v in focus]}


def tokens(text):
    """The caption words exactly as film.js splits them."""
    parts = []
    for seg in re.split(r"(\[\[|\]\])", TASHKEEL.sub("", text)):
        if seg in ("[[", "]]"): continue
        for w in seg.split():
            if re.fullmatch(r"[.،؟!:…]+", w) and parts: parts[-1] += w
            else: parts.append(w)
    return parts


def cue(toks, c):
    if isinstance(c, (int, float)): return c
    word, occ = (c.split("#") + ["1"])[:2]
    word = TASHKEEL.sub("", word)
    hits = [i for i, w in enumerate(toks) if word in w]
    if len(hits) < int(occ): raise SystemExit(f"cue {c!r} not found in {toks}")
    return hits[int(occ) - 1]


def resolve(o, toks):
    if isinstance(o, dict):
        return {k: (cue(toks, v) if (k == "at" or k.endswith("At") or k in ("sideDim", "done")) and isinstance(v, str)
                    else [cue(toks, x) for x in v] if k == "cues" else resolve(v, toks)) for k, v in o.items()}
    if isinstance(o, list): return [resolve(x, toks) for x in o]
    return o


def ph(name, frames=(), chips=(), focus=None):
    return ("photo", name, list(frames), list(chips), focus)


EP4_LINE5 = (("ولهذا تشملُ برامجُنا [[ورشاً عمليةً للمعلّمين]] أيضاً.", [{"t": "ورش للمعلّمين", "icon": "teacher", "at": "ورشا", "x": 690, "y": 165, "col": AMBER}])
             if EP4_WORKSHOPS else
             ("ولهذا تبدأُ المدرسةُ الذكيةُ [[بمعلّمٍ مستعدّ]].", [{"t": "معلّم مستعدّ", "icon": "teacher", "at": "بمعلم", "x": 690, "y": 165, "col": AMBER}]))

EPISODES = {
    1: dict(
        title="طلابُنا يستخدمونه… فهل يفهمونه؟",
        closing="نُعِدُّ جيلاً يفهمُ التقنيةَ ويصنعُها",
        scenes=[
            dict(text="طلابُنا يستخدمون [[الذكاءَ الاصطناعيَّ]] كلَّ يوم: في الهاتف، وفي الواجبات، وفي الألعاب.", vis="daily", dur=6.0, args={"cues": [7, 9, 11]}),
            dict(text="لكنّ السؤالَ الحقيقيَّ ليس: هل يستخدمونه؟ بل: [[هل يفهمونه؟]]", vis="question", dur=4.6, args={"cues": [5, 8]}),
            dict(text="هل يعرفون كيف [[يتعلّمُ الحاسوبُ]] من البيانات؟ ومتى يُخطئ؟ وكيف يتحقّقون مما يقرؤون؟", vis="learn", dur=6.5, args={"cues": [3, 8, 10]}),
            dict(text="هذه ليست أسئلةً للمبرمجين فقط… بل [[لكلِّ طالب]].", vis="everyone", dur=4.0, args={"cues": [6]}),
            dict(text="المدرسةُ التي تعلّمُ طلابَها فهمَ الذكاءِ الاصطناعيّ، تُعِدُّهم [[لعالمٍ يتغيّرُ كلَّ يوم]].", vis="photo", dur=6.0,
                 args=ph("lab-wide-electronics", [{"box": [0.44, 0.49, 0.73, 0.57], "label": "حقائب إلكترونيات"}],
                         [{"t": "فهم", "icon": "brain", "at": 4, "x": 700, "y": 150, "col": AMBER},
                          {"t": "بناء", "icon": "wrench", "at": 8, "x": 210, "y": 760, "col": TEAL}])),
            dict(text="أكاديميةُ الذكاءِ الاصطناعيّ… نُعِدُّ جيلاً [[يفهمُ التقنيةَ ويصنعُها]].", vis="brand", dur=4.6),
        ]),
    2: dict(
        title="من مستخدمٍ إلى [[صانع]]",
        closing="من مستخدمٍ إلى صانع",
        orb=["smartphone", "code", "bot", "wrench", "circuit", "sparkles"],
        scenes=[
            dict(text="هناك فرقٌ كبيرٌ بين طالبٍ يستخدمُ التطبيق، وطالبٍ [[يبني تطبيقاً]].", vis="versus",
                 args={"items": [{"icon": "smartphone", "label": "يستخدم", "col": MUTED, "at": "يستخدم"},
                                 {"icon": "code", "label": "يبني", "col": AMBER, "at": "يبني"}], "win": 1, "arrow": True}),
            dict(text="الأولُ ينتظرُ ما يصنعُه الآخرون… والثاني يرى مشكلةً، [[فيصنعُ لها حلّاً]].", vis="flow",
                 args={"side": {"icon": "hourglass", "label": "ينتظر", "col": MUTED, "at": "ينتظر"}, "sideDim": "والثاني",
                       "nodes": [{"icon": "help", "label": "مشكلة", "col": RED, "at": "مشكلة"},
                                 {"icon": "lightbulb", "label": "فكرة", "col": AMBER, "at": "فيصنع"},
                                 {"icon": "check", "label": "حلّ", "col": GREEN, "at": "لها"}], "done": "حلا"}),
            dict(text="حين يركّبُ الطالبُ دارةً بيديه، ويبرمجُ روبوتاً، ويضيفُ إليه مستشعراً، يتحوّلُ الذكاءُ الاصطناعيُّ من شيءٍ غامضٍ إلى [[أداةٍ في يده]].", vis="photo",
                 args=ph("boys-rangefinder-robot", [{"box": [0.46, 0.64, 0.57, 0.71], "label": "مستشعر مسافة"}],
                         [{"t": "دارة", "icon": "circuit", "at": "دارة", "x": 700, "y": 120, "col": TEAL},
                          {"t": "روبوت", "icon": "bot", "at": "روبوتا", "x": 700, "y": 215, "col": AMBER},
                          {"t": "مستشعر", "icon": "radar", "at": "مستشعرا", "x": 700, "y": 310, "col": SKY}])),
            dict(text="هكذا نصنعُ جيلَ المبتكرين: [[بالتجربةِ والبناء]]، لا بالحفظ.", vis="stack",
                 args={"at": "هكذا", "no": {"t": "لا بالحفظ", "at": "بالحفظ"},
                       "chips": [{"t": "التجربة", "icon": "flask", "at": "بالتجربة"}, {"t": "البناء", "icon": "blocks", "at": "والبناء"}]}),
            dict(text="أكاديميةُ الذكاءِ الاصطناعيّ… [[من مستخدمٍ إلى صانع]].", vis="brand"),
        ]),
    3: dict(
        title="مهاراتٌ لا تُحفَظ… بل تُبنى",
        closing="مهاراتُ المستقبل، تبدأُ اليوم",
        orb=["brain", "puzzle", "users", "palette", "rocket", "sparkles"],
        scenes=[
            dict(text="وظائفُ كثيرةٌ سيعملُ فيها طلابُنا [[لم تُخترَعْ بعد]].", vis="bubbles",
                 args={"center": "user", "icons": ["q", "rocket", "q", "cpu", "q", "bot", "q", "globe"],
                       "chip": {"t": "وظائف لم تُخترع بعد", "icon": "help", "at": "تخترع"}}),
            dict(text="فما الذي [[نعلّمُهم اليوم]]؟", vis="bigq", args={"icons": ["book", "school", "lightbulb", "users", "brain", "rocket"]}),
            dict(text="التفكيرَ الناقد، وحلَّ المشكلات، والعملَ ضمنَ فريق، [[والإبداع]].", vis="cards",
                 args={"items": [{"icon": "brain", "label": "التفكير الناقد", "at": "التفكير"},
                                 {"icon": "puzzle", "label": "حلّ المشكلات", "at": "وحل"},
                                 {"icon": "users", "label": "العمل ضمن فريق", "at": "والعمل"},
                                 {"icon": "palette", "label": "الإبداع", "at": "والإبداع"}]}),
            dict(text="هذه المهاراتُ لا تُحفَظُ من كتاب… بل [[تُبنى في مشروعٍ حقيقيّ]]، يخطئُ فيه الطالبُ ويجرّبُ من جديدٍ حتى ينجح.", vis="loop",
                 args={"center": [{"icon": "bookx", "col": RED, "at": 0}, {"icon": "rocket", "col": AMBER, "at": "مشروع"}],
                       "nodes": [{"icon": "wrench", "label": "يبني", "col": TEAL, "at": "تبنى"},
                                 {"icon": "x", "label": "يخطئ", "col": RED, "at": "يخطئ"},
                                 {"icon": "refresh", "label": "يجرّب", "col": SKY, "at": "ويجرب"},
                                 {"icon": "check", "label": "ينجح", "col": GREEN, "at": "ينجح"}]}),
            dict(text="وهذا ما يحدثُ حين يتعلّمُ الطلابُ الذكاءَ الاصطناعيَّ [[بأيديهم]].", vis="photo",
                 args=ph("girls-sound-kit-build", [{"box": [0.34, 0.49, 0.48, 0.58], "label": "مستشعر صوت"}],
                         [{"t": "بأيديهم", "icon": "hand", "at": "بأيديهم", "x": 690, "y": 770, "col": AMBER}])),
            dict(text="أكاديميةُ الذكاءِ الاصطناعيّ… [[مهاراتُ المستقبل، تبدأُ اليوم]].", vis="brand"),
        ]),
    4: dict(
        title="المعلّم في عصر [[الذكاء الاصطناعي]]",
        closing="مع المعلّم، خطوةً بخطوة",
        orb=["teacher", "sparkles", "chart", "clock", "lightbulb", "users"],
        scenes=[
            dict(text="هل سيحلُّ الذكاءُ الاصطناعيُّ [[محلَّ المعلّم]]؟", vis="replace", args={"at": "محل"}),
            dict(text="لا. لكنّ المعلّمَ الذي يُتقنُ أدواتِه [[سيصنعُ فرقاً كبيراً]] في صفّه.", vis="hub",
                 args={"center": "teacher", "col": AMBER, "stamp": {"t": "لا", "at": 0, "hold": .9}, "stagger": .14,
                       "items": [{"icon": i, "at": "أدواته"} for i in ("sparkles", "chart", "layers", "bot", "lightbulb")]}),
            dict(text="يوفّرُ الوقتَ في التحضير، ويصمّمُ أنشطةً تفاعلية، ويتابعُ [[تقدّمَ كلِّ طالبٍ]] بطريقته.", vis="cards",
                 args={"items": [{"icon": "clock", "label": "وقت التحضير", "at": "يوفر"},
                                 {"icon": "puzzle", "label": "أنشطة تفاعلية", "at": "ويصمم"},
                                 {"icon": "chart", "label": "تقدّم كل طالب", "at": "ويتابع"}]}),
            dict(text="المعلّمُ يبقى [[قلبَ العمليةِ التعليمية]]… والذكاءُ الاصطناعيُّ يمنحُه أدواتٍ جديدة.", vis="hub",
                 args={"center": "heart", "col": AMBER, "label": "المعلّم", "labelIcon": "teacher", "labelAt": 0, "stagger": .14,
                       "items": [{"icon": i, "at": "يمنحه"} for i in ("bot", "sparkles", "cpu", "layers")]}),
            dict(text=EP4_LINE5[0], vis="photo",
                 args=ph("class-what-is-ai", [{"box": [0.18, 0.30, 0.75, 0.59], "label": "ما هو الذكاء الاصطناعي؟", "below": True}], EP4_LINE5[1])),
            dict(text="أكاديميةُ الذكاءِ الاصطناعيّ… [[مع المعلّم، خطوةً بخطوة]].", vis="brand"),
        ]),
    5: dict(
        title="الذكاء الاصطناعي… بأمان",
        closing="نعلّمُ التقنيةَ، ونعلّمُ أخلاقيّاتِها",
        orb=["shield", "lock", "check", "search", "heart", "sparkles"],
        scenes=[
            dict(text="أدواتُ الذكاءِ الاصطناعيّ [[بين أيدي الأطفالِ اليوم]]، شئنا أم أبينا.", vis="daily",
                 args={"items": [[700, 230, "message", "محادثة", TEAL], [720, 660, "palette", "صور", AMBER], [180, 450, "wave", "صوت", SKY]],
                       "cues": [0, 1, 2], "extra": {"t": "بين أيدي الأطفال", "icon": "hand", "at": "أيدي", "col": AMBER}}),
            dict(text="فهل نتركُهم [[وحدَهم]] معها؟", vis="alone", args={"at": "وحدهم"}),
            dict(text="يحتاجُ الطالبُ أن يعرفَ متى يثقُ بالإجابة، ومتى يتحقّق، وكيف يحمي بياناتِه، ولماذا [[لا يتركُ الآلةَ تفكّرُ عنه]].", vis="cards",
                 args={"hub": "shield", "items": [{"icon": "check", "label": "متى يثق", "at": "يثق"},
                                                  {"icon": "search", "label": "متى يتحقّق", "at": "يتحقق"},
                                                  {"icon": "lock", "label": "يحمي بياناته", "at": "يحمي"},
                                                  {"icon": "brain", "label": "يفكّر بنفسه", "at": "يترك"}]}),
            dict(text="هذا لا يأتي صدفة… بل [[ببرنامجٍ منظّم]]، يناسبُ عمرَه، وبإشرافِ المدرسة.", vis="flow",
                 args={"side": {"icon": "shield", "label": "لا يأتي صدفة", "col": MUTED, "at": 0}, "sideDim": "ببرنامج",
                       "nodes": [{"icon": "layers", "label": "برنامج منظّم", "col": TEAL, "at": "ببرنامج"},
                                 {"icon": "user", "label": "يناسب عمره", "col": AMBER, "at": "يناسب"},
                                 {"icon": "school", "label": "بإشراف المدرسة", "col": GREEN, "at": "وبإشراف"}], "done": "المدرسة"}),
            dict(text="أكاديميةُ الذكاءِ الاصطناعيّ… [[نعلّمُ التقنيةَ، ونعلّمُ أخلاقيّاتِها]].", vis="brand"),
        ]),
    6: dict(
        title="ابدأوا [[مبكراً]]",
        closing="نبدأُ من الفضول",
        orb=["smile", "help", "sprout", "flask", "blocks", "sparkles"],
        scenes=[
            dict(text="في عمرِ السادسة، [[يسألُ الطفلُ عن كلِّ شيء]].", vis="bubbles",
                 args={"center": "smile", "icons": ["q", "sun", "q", "star", "q", "globe", "q", "sprout", "q", "bot"],
                       "chip": {"t": "6 سنوات", "at": "السادسة"}}),
            dict(text="وهذا الفضولُ هو [[أفضلُ بدايةٍ]] لتعلّمِ العلومِ والتكنولوجيا.", vis="grow",
                 args={"top": {"icon": "lightbulb", "at": "بداية"},
                       "items": [{"icon": "flask", "label": "العلوم", "at": "العلوم"}, {"icon": "cpu", "label": "التكنولوجيا", "at": "والتكنولوجيا"}]}),
            dict(text="في برنامجِنا للمرحلةِ الابتدائية [[«رحلةُ علماءِ المستقبل»]]: خمسَ عشرةَ جلسة، وثلاثون ساعةً من التجربةِ والبناءِ واللعبِ الهادف.", vis="stats",
                 args={"title": "رحلة علماء المستقبل", "sub": "المرحلة الابتدائية", "icon": "rocket",
                       "nums": [{"v": 15, "label": "جلسة", "at": "خمس"}, {"v": 30, "label": "ساعة", "at": "وثلاثون"}],
                       "chips": [{"t": "تجربة", "icon": "flask", "at": "التجربة"}, {"t": "بناء", "icon": "blocks", "at": "والبناء"},
                                 {"t": "لعب هادف", "icon": "puzzle", "at": "واللعب"}]}),
            dict(text="يبني الأطفالُ ويبرمجون، ويختمون البرنامجَ [[بيومٍ يعرضون فيه مشاريعَهم]].", vis="photo",
                 args=ph("girl-wedo-robot-2", [{"box": [0.24, 0.36, 0.4, 0.58], "label": "روبوت ليغو"}],
                         [{"t": "يبني", "icon": "blocks", "at": "يبني", "x": 700, "y": 640, "col": TEAL},
                          {"t": "يبرمج", "icon": "code", "at": "ويبرمجون", "x": 700, "y": 735, "col": SKY},
                          {"t": "يوم المشاريع", "icon": "trophy", "at": "بيوم", "x": 640, "y": 830, "col": AMBER}])),
            dict(text="كلّما بدأنا مبكراً، [[كبُرتِ الثقةُ]] مع الطفل.", vis="chart",
                 args={"lines": [{"start": 0, "h": 1, "icon": "star", "col": TEAL, "at": 0, "draw": 2.2, "label": "نبدأ مبكراً"}],
                       "top": {"t": "الثقة", "icon": "star", "at": "الثقة"}}),
            dict(text="أكاديميةُ الذكاءِ الاصطناعيّ… [[نبدأُ من الفضول]].", vis="brand"),
        ]),
    7: dict(
        title="من فكرةٍ إلى [[مشروع]]",
        closing="من فكرةٍ إلى مشروع",
        orb=["sprout", "droplet", "cpu", "code", "lightbulb", "sparkles"],
        scenes=[
            dict(text="تلاحظُ طالبةٌ أنّ نباتاتِ الصفِّ [[تذبل]].", vis="plant", args={"stage": 0, "dryAt": "تذبل"}),
            dict(text="بدلَ أن تنتظر، تسأل: [[ماذا لو عرفتِ التربةُ متى تعطش؟]]", vis="plant", args={"stage": 1, "askAt": "تسأل", "ideaAt": "تعطش"}),
            dict(text="تضيفُ مستشعرَ رطوبة، وتبرمجُ مضخّةً صغيرة… [[فيسقي النظامُ النباتاتِ وحدَه]].", vis="plant",
                 args={"stage": 2, "sensorAt": "مستشعر", "chipAt": "وتبرمج", "pumpAt": "مضخة", "waterAt": "فيسقي"}),
            dict(text="في هذا المشروعِ الصغير: علوم، وبرمجة، وحلُّ مشكلات، [[وثقةٌ بالنفس]].", vis="cards",
                 args={"items": [{"icon": "flask", "label": "علوم", "at": "علوم"}, {"icon": "code", "label": "برمجة", "at": "وبرمجة"},
                                 {"icon": "puzzle", "label": "حلّ مشكلات", "at": "وحل"}, {"icon": "star", "label": "ثقة بالنفس", "at": "وثقة"}]}),
            dict(text="هكذا يصبحُ التعلّمُ حقيقيّاً، [[حين يبدأُ من سؤال]].", vis="photo",
                 args=ph("girls-circuit-board", [{"box": [0.46, 0.58, 0.7, 0.84], "label": "دارة مستشعر ضوء", "below": True}],
                         [{"t": "تعلّم حقيقي", "icon": "lightbulb", "at": "حقيقيا", "x": 700, "y": 120, "col": AMBER},
                          {"t": "يبدأ من سؤال", "icon": "help", "at": "سؤال", "x": 230, "y": 120, "col": TEAL}])),
            dict(text="أكاديميةُ الذكاءِ الاصطناعيّ… [[من فكرةٍ إلى مشروع]].", vis="brand"),
        ]),
    8: dict(
        title="العالمُ يتحرّك… فمتى نبدأ؟",
        closing="شريكُ المدرسةِ في هذا التحوّل",
        orb=["globe", "school", "handshake", "map", "rocket", "sparkles"],
        scenes=[
            dict(text="في المنطقةِ حولَنا، [[يدخلُ الذكاءُ الاصطناعيُّ الصفوفَ]] الدراسية.", vis="globe",
                 args={"pins": [{"x": 40, "y": -70}, {"x": 130, "y": -10}, {"x": -40, "y": 40}, {"x": 90, "y": 100}, {"x": 190, "y": 60}],
                       "chips": [{"t": "الصفوف الدراسية", "icon": "school", "at": "الصفوف"}]}),
            dict(text="في الإمارات، أصبح [[جزءاً من المنهاجِ المدرسيّ]]، ويتعرّفُ أطفالُ الروضةِ إلى مفاهيمِه الأولى من خلال اللعب.", vis="globe",
                 args={"zoom": 1.12, "cy": 380, "pins": [{"x": 110, "y": 20, "col": AMBER, "label": "الإمارات", "at": "الإمارات", "icon": "flag"}],
                       "chips": [{"t": "المنهاج المدرسي", "icon": "book", "at": "المنهاج"}, {"t": "الروضة", "icon": "smile", "at": "الروضة"},
                                 {"t": "اللعب", "icon": "puzzle", "at": "اللعب"}]}),
            dict(text="السؤالُ لم يعدْ: هل ندخلُ هذا العالم؟ بل: [[متى نبدأ؟]]", vis="bigq",
                 args={"glyphs": [{"t": "هل؟", "at": "هل", "col": MUTED}, {"t": "متى؟", "at": "متى", "col": AMBER}],
                       "icons": ["clock", "calendar", "rocket", "globe", "school", "timer"]}),
            dict(text="المدرسةُ التي تبدأُ اليوم، تمنحُ طلابَها [[سنواتٍ من السبق]].", vis="chart",
                 args={"lines": [{"start": 0, "h": .95, "icon": "rocket", "col": TEAL, "at": 0, "label": "تبدأ اليوم", "draw": 1.6},
                                 {"start": .42, "h": .45, "icon": "hourglass", "col": MUTED, "at": 1, "label": "تنتظر", "draw": 1.1}],
                       "gap": {"t": "سنوات من السبق", "at": "سنوات"}}),
            dict(text="ولا تحتاجُ أن تبدأَ [[وحدَها]].", vis="partner", args={"at": "تبدأ"}),
            dict(text="أكاديميةُ الذكاءِ الاصطناعيّ… [[شريكُ المدرسةِ في هذا التحوّل]].", vis="brand"),
        ]),
    9: dict(
        title="كلُّ طالبٍ [[يستطيع]]",
        closing="كلُّ طالبٍ يستطيع",
        orb=["users", "star", "blocks", "bot", "heart", "sparkles"],
        scenes=[
            dict(text="يعتقدُ البعضُ أنّ البرمجةَ والذكاءَ الاصطناعيَّ [[للعباقرةِ فقط]].", vis="team",
                 args={"mode": "genius", "chip": {"t": "للعباقرة فقط؟", "at": "للعباقرة", "icon": "crown"}}),
            dict(text="لكنّ ما نراه في صفوفِنا [[يقولُ غيرَ ذلك]].", vis="photo",
                 args=ph("lab-wide-lego", [{"box": [0.41, 0.54, 0.63, 0.63], "label": "ليغو WeDo 2.0"}],
                         [{"t": "في صفوفنا", "icon": "school", "at": "صفوفنا", "x": 640, "y": 120, "col": TEAL}])),
            dict(text="طالبٌ هادئٌ يكتشفُ أنه [[يحبُّ البناء]]، وطالبةٌ تبرمجُ أولَ روبوتٍ لها، [[فتلمعُ عيناها]].", vis="cards",
                 args={"items": [{"icon": "blocks", "label": "يحبّ البناء", "at": "يحب", "col": TEAL},
                                 {"icon": "bot", "label": "أول روبوت", "at": "روبوت", "col": AMBER}], "burstAt": "فتلمع"}),
            dict(text="حين يتعلّمُ الطلابُ بأيديهم، في فريقٍ واحد، يكتشفُ كلٌّ منهم [[قدرةً لم يكنْ يعرفُها]].", vis="team",
                 args={"mode": "all", "linkAt": "فريق", "allAt": "يكتشف"}),
            dict(text="والثقةُ هي [[أجملُ ما يخرجُ به الطالبُ]] من كلِّ مشروع.", vis="burst", args={"icon": "award", "label": "الثقة", "labelAt": 0}),
            dict(text="أكاديميةُ الذكاءِ الاصطناعيّ… [[كلُّ طالبٍ يستطيع]].", vis="brand"),
        ]),
    10: dict(
        title="المدرسة التي [[نحلم بها]]",
        closing="معاً نصنعُ المدرسةَ التي يستحقُّها أطفالُنا",
        orb=["school", "heart", "star", "rocket", "users", "sparkles"],
        scenes=[
            dict(text="تخيّلوا مدرسةً [[يسألُ فيها الطالبُ أكثرَ مما يحفظ]].", vis="bubbles",
                 args={"center": "school", "col": AMBER, "icons": ["q", "lightbulb", "q", "rocket", "q", "star"],
                       "chip": {"t": "تخيّلوا", "icon": "sparkles", "at": 0, "col": TEAL}}),
            dict(text="يبني، ويجرّب، ويخطئ… [[ثم يحاولُ من جديد]].", vis="loop",
                 args={"center": [{"icon": "lightbulb", "col": AMBER}],
                       "nodes": [{"icon": "blocks", "label": "يبني", "col": TEAL, "at": "يبني"}, {"icon": "flask", "label": "يجرّب", "col": SKY, "at": "ويجرب"},
                                 {"icon": "x", "label": "يخطئ", "col": RED, "at": "ويخطئ"}, {"icon": "refresh", "label": "يحاول من جديد", "col": GREEN, "at": "يحاول"}]}),
            dict(text="يتعاملُ مع الذكاءِ الاصطناعيّ [[بثقةٍ ومسؤولية]]، ويستخدمُه ليصنعَ حلولاً لمجتمعِه.", vis="cards",
                 args={"hub": "user", "items": [{"icon": "star", "label": "بثقة", "at": "بثقة", "col": AMBER},
                                                {"icon": "shield", "label": "بمسؤولية", "at": "ومسؤولية", "col": TEAL},
                                                {"icon": "heart", "label": "حلول لمجتمعه", "at": "حلولا", "col": GREEN}]}),
            dict(text="هذه ليست مدرسةَ المستقبلِ البعيد… إنها مدرسةٌ [[يمكنُ أن تبدأَ هذا العام]].", vis="photo",
                 args=ph("teens-certificates", [], [{"t": "هذا العام", "icon": "calendar", "at": "هذا", "x": 450, "y": 800, "col": AMBER}])),
            dict(text="أكاديميةُ الذكاءِ الاصطناعيّ… [[معاً نصنعُ المدرسةَ التي يستحقُّها أطفالُنا]].", vis="brand"),
        ]),
}


T_TITLE, T_END, LEAD = 2.2, 3.4, .15
EARLY = .06                                 # light each caption word a touch before it is heard


def estimate(text):
    return round(max(2.6, len(tokens(text)) / WPS + .9), 2)


def episode(n):
    e = EPISODES[n]
    scenes = []
    for i, s in enumerate(e["scenes"], 1):
        s = dict(s)
        toks = tokens(s["text"])
        a = s.get("args")
        if isinstance(a, tuple) and a and a[0] == "photo":
            _, name, frames, chips, focus = a
            a = photo_args(name, frames, chips, focus)
        if s["vis"] == "brand":
            a = dict(a or {}, orb=e.get("orb")) if e.get("orb") else a
        s["args"] = resolve(a, toks) if a else None
        clip = AUDIO / f"ep{n:02d}" / f"s{i:02d}.mp3"
        if clip.exists():   # real voice: the scene lasts as long as its clip plus a short breath
            d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(clip)]))
            s["dur"] = round(d + .55, 2)
        elif not s.get("dur"):
            s["dur"] = estimate(s["text"])
        wt = AUDIO / f"ep{n:02d}" / f"s{i:02d}.words.json"
        if wt.exists():     # word start times from the voice, when the recording gives them
            s["wt"] = [round(max(0.0, LEAD + t - EARLY), 3) for t in json.loads(wt.read_text())]
        scenes.append(s)
    return {"n": n, "title": e["title"], "closing": e["closing"], "scenes": scenes}


def page(n, fmt):
    h = (HERE / "template.html").read_text(encoding="utf-8")
    h = h.replace("__FMT__", fmt).replace("__EP__", json.dumps(episode(n), ensure_ascii=False))
    out = HERE / f"ep{n:02d}_{fmt}.html"
    out.write_text(h, encoding="utf-8")
    return out


def timeline(n):
    ep = episode(n)
    starts, t = [], T_TITLE
    for s in ep["scenes"]:
        starts.append(t); t += s["dur"]
    return ep, starts, t + T_END, t


def render(n, fmt, out=None):
    pg = page(n, fmt)
    ep, starts, total, end_start = timeline(n)
    work = HERE / "out" / f"ep{n:02d}_{fmt}_film"
    if work.exists():
        for f in work.glob("*.mp4"): f.unlink()
    subprocess.run([sys.executable, str(FILM), "capture", str(pg), str(work)], check=True)
    adir = AUDIO / f"ep{n:02d}"
    clips = [f"{adir / f's{i:02d}.mp3'}@{starts[i - 1] + LEAD:.3f}" for i in range(1, len(starts) + 1) if (adir / f"s{i:02d}.mp3").exists()]
    wav = work / "mix.wav"
    subprocess.run([sys.executable, str(HERE / "audio.py"), str(wav), f"{total:.3f}", f"{T_TITLE}", f"{end_start:.3f}", *clips], check=True)
    out = out or str(ROOT / "academy" / "series-school-ai" / f"ep{n:02d}" / f"school-ai-ep{n:02d}-{fmt}.mp4")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, str(FILM), "join", str(work), str(wav), out], check=True)
    return out


def lines(n):
    """The narration text for each scene, tashkeel kept, highlight marks removed (what the voice reads)."""
    return [re.sub(r"\[\[|\]\]", "", sc["text"]) for sc in EPISODES[n]["scenes"]]


def split(n, src):
    """Cut one recording of a whole episode into one clip per scene at its pauses.

    Chooses the pauses whose segments best match each line's expected length (from its word count),
    preferring longer pauses, then writes audio/epNN/sNN.mp3 and prints each clip with its line."""
    import math
    k = len(EPISODES[n]["scenes"])
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-af", "silencedetect=noise=-38dB:d=0.18", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
    S = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    E = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)] + [dur]
    sil = list(zip(S, E[:len(S)]))
    head = sil[0][1] if sil and sil[0][0] < .05 else 0.0
    tail = sil[-1][0] if sil and sil[-1][1] >= dur - .05 else dur
    cand = [(a, b) for a, b in sil if a > head + .3 and b < tail - .3]
    if len(cand) < k - 1:
        raise SystemExit(f"only {len(cand)} pauses found, {k - 1} needed")
    words = [len(tokens(t)) for t in lines(n)]
    total = tail - head
    exp = [total * w / sum(words) for w in words]
    INF = float("inf")
    # best[j][c] = cost of ending segment j at pause c
    best = [[INF] * len(cand) for _ in range(k)]
    prev = [[-1] * len(cand) for _ in range(k)]
    for c, (a, b) in enumerate(cand):
        best[0][c] = math.log((a - head) / exp[0]) ** 2 - .8 * (b - a)
    for j in range(1, k - 1):
        for c, (a, b) in enumerate(cand):
            for q in range(c):
                if best[j - 1][q] == INF: continue
                seg = a - cand[q][1]
                if seg <= .3: continue
                v = best[j - 1][q] + math.log(seg / exp[j]) ** 2 - .8 * (b - a)
                if v < best[j][c]: best[j][c], prev[j][c] = v, q
    last = min(range(len(cand)), key=lambda c: best[k - 2][c] + (math.log((tail - cand[c][1]) / exp[-1]) ** 2 if tail - cand[c][1] > .3 else INF))
    picks = [last]
    for j in range(k - 2, 0, -1): picks.append(prev[j][picks[-1]])
    picks = picks[::-1]
    bounds = [head] + [x for c in picks for x in cand[c]] + [tail]
    out = AUDIO / f"ep{n:02d}"; out.mkdir(parents=True, exist_ok=True)
    for i in range(k):
        a, b = max(0, bounds[2 * i] - .06), min(dur, bounds[2 * i + 1] + .12)
        dst = out / f"s{i + 1:02d}.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src, "-ac", "1", "-ar", "44100",
                        "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse", "-c:a", "libmp3lame", "-q:a", "2", str(dst)], check=True)
        print(f"s{i + 1:02d} {b - a:5.2f}s (expected {exp[i]:4.1f}s)  {lines(n)[i]}")


def plan():
    for n in EPISODES:
        ep, starts, total, _ = timeline(n)
        print(f"ep{n:02d}  {total:5.1f}s  " + "  ".join(f"{s['vis']}:{s['dur']:.1f}" for s in ep["scenes"]))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "plan":
        plan(); sys.exit()
    if cmd == "lines":
        print("\n".join(lines(int(sys.argv[2])))); sys.exit()
    if cmd == "split":
        split(int(sys.argv[2]), sys.argv[3]); sys.exit()
    n, fmt = int(sys.argv[2]), sys.argv[3]
    if cmd == "render":
        print(render(n, fmt, sys.argv[4] if len(sys.argv) > 4 else None)); sys.exit()
    pg = page(n, fmt)
    if cmd == "stills":
        times = sys.argv[4]
        if times == "mid":
            _, starts, total, _ = timeline(n)
            ep = episode(n)
            times = ",".join(f"{st + s['dur'] * .78:.2f}" for st, s in zip(starts, ep["scenes"]))
        subprocess.run([sys.executable, str(FILM), "stills", str(pg), str(HERE / "out" / f"ep{n:02d}_{fmt}"), times], check=True)
    else:
        print(pg)
