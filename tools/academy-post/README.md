# AI Academy MENA post images

`build.py` renders the Academy's 1080×1350 post images: a real program photo in a framed
card, an AI layer on the photo, glowing icon badges around the card, and a text panel in the
Academy look (navy `#0B1530`, teal `#2EE6C5`, amber `#FFB547`, Space Grotesk + IBM Plex
Sans Arabic).

**Always blur faces.** Photos come only from `academy/photos/`, where every face is already
blurred. A new photo goes through `blur_faces.py` first (see below).

## Run

```bash
cd tools/academy-post
npm install                          # fonts and icons, from package.json
pip install pillow numpy playwright  # plus `playwright install chromium` if no browser is present
python3 build.py all                 # writes out/academy-<post key>.jpg for every entry in POSTS
python3 build.py en-labs             # or one post key
python3 plan.py lab-wide-lego 370 plan.jpg [ZOOM] [CX]   # map heads and objects on the card before placing effects
python3 story.py POST.jpg POST-story.jpg  # 1080x1920 Facebook story from a 1080x1350 post image
```

Facebook posts and stories are Arabic only: build them from an Arabic post (`dir="rtl"`), which
also writes the AI panels in Arabic. Every Facebook post also goes out as a story.

## A post

Each entry in `POSTS` holds:

- `photo`, `top`, optional `zoom` and `cx`: a file name from `academy/photos/` (no extension),
  the first source row of the card window, and a zoom (1.3 = closer) centred on `cx`. The
  card is 952×660.
- `nodes` and `arcs`: the badge ring around the card. `(lucide icon, x, y, size, colour)`,
  colours `t` teal, `a` amber, `w` blue-white, `m` small dark mini.
- `fx`: the AI layer on the photo (leave it out for a plain photo):
  - `frames`: detection frames with a label on kits, robots and tablets, from the photo's
    `objects` (`dict(obj=0, pos="bottom")`). Never put a frame on a person.
  - `holo`: a hologram rising from an object or a point (`dict(obj=0, icon="bot")`,
    `dict(card=[x, y], icon="cpu", h=96, r=28, color="a")`).
  - `panels`: floating glass panels, `type` one of `code`, `ai`, `chart`, `wave`, `sensor`
    (`dict(card=[x, y], type="code", w=180, tilt=-4)`). A panel can cover a blurred poster.
  - `net`: a neural-network constellation in a background zone (photo fractions).
  - `sparkles`: how many sparkles, placed off the heads.
- `kicker`, `headline`, `body`, `foot_a`, `foot_b`: the text panel. `h1` sets the headline
  size in px; `dir` is `ltr` or `rtl`.
- Arabic: wrap Latin words and phone numbers in `class="lat"`. A numeric range goes in
  `class="rng"` so it reads right to left. Avoid headline words with tall diacritics
  (shadda with damma): they reach into the kicker line.

The script prints the text boxes, badge/text collisions (`coll`), anything outside the 64 px
margins (`over`) and any badge or effect touching a blurred head (`on_faces`). All three
lists must be empty. Then look at the rendered JPG at full size.

## A new photo

```bash
python3 -m venv venv-face && venv-face/bin/pip install opencv-python-headless pillow ai-edge-litert
venv-face/bin/pip install --no-deps face-detection-tflite
venv-face/bin/python blur_faces.py IN.jpg ../../academy/photos/NAME.jpg --meta ../../academy/photos/NAME.json --check check.jpg
```

Open `check.jpg`: red outlines are blurred faces, magenta are faces you added, orange boxes
are blurred school names or crests, yellow dashed boxes are suggestions that were NOT blurred.
For every face without an outline, add its box to `faces_manual` in the JSON (fractions of the
image) and run again from the ORIGINAL photo. Add `objects` to the JSON for the effects. Keep
the original outside the repository.

## Daily Facebook videos (reels)

```bash
python3 reel.py KEY --stills   # stills at 0, 3.2 and 6 s to check before filming
python3 reel.py KEY            # out/reel-KEY.mp4: 1080x1920, 13 s, with music (reel_audio.py)
python3 reel.py all
```

`REELS` in reel.py holds one entry per video: a photo from `academy/photos/`, the object to frame
(`obj`, from the photo's JSON), the focus point of the slow zoom, the hologram icon (`show_holo=False`
or `holo_dx` keeps it off a person's head), the Arabic headline and three chips. The reel ends on the
contact card. Filmed with `tools/nabeeh-post/film.py`. Check stills and frames from the finished MP4:
no face visible, no effect on a head.

## "From zero to hero" kids videos (من الصفر إلى البطل), the daily Facebook video

```bash
STILLS=4.6,8.2,11.8,16.4 python3 hero.py 1 --stills   # check frames first
python3 hero.py 1        # out/hero-ep1.mp4: 1080x1920, 22 s, upbeat music from hero_audio.py
python3 hero.py all
```

A game-style journey per episode: a "level 0" title card (the cover frame), three level-up cards with real program
photos (focus and zoom per card, crop on hands and kits rather than faces), stars and an XP bar filling, a hero moment
with confetti, and the contact card. Episodes live in `EPISODES` in hero.py; add new ones for each week
(a new skill per episode, Arabic only). Every face in the photos is already blurred.

## New Facebook style (fb2.py, from 20 Dec 2026)

```bash
python3 fb2.py plan KEY      # /tmp/fb2_plan_KEY.jpg: the photo crop with face boxes and a 100 px grid
python3 fb2.py KEY           # out/academy-KEY.jpg (quizzes also write KEY-answer for the story)
```

A full-bleed photo with an AI-vision layer, a big headline with a marked word, one line, and a comment
bubble with the post's question (more comments). Layouts in `POSTS`: `moment` (stamp sticker, confetti and
sparkles off the heads), `anatomy` (callouts from kit parts to glass tags; label only parts you can see),
`quiz` (three answers; the story uses the `-answer` image). Photos whose faces are covered by emoji stickers
(group-table, teens-certificates) need their heads listed in `heads` (page coordinates from the plan), since
the JSON lists only blurred faces. The script prints `on_faces`, `over` and `coll`; all must be empty.

## Gallery titles (aiaj.xyz)

Every Academy post image in a dated folder shows up by itself in the post gallery on aiaj.xyz
(home page section and `/gallery`). Give each new image a creative title, in Arabic and English,
in `academy/gallery-titles.json`, in the same commit as the image. The key is the date folder and
the file name without `academy-`, the platform word, `-story`, `-cover` and `.jpg`, so a post and
its story share one title: `2026-12-06/academy-sound-facebook-ar.jpg` -> `2026-12-06/sound-ar`.
Only published images go in the dated folders, so only blurred faces reach the gallery.

The gallery shows only images that have an entry in that file. Two more fields per entry:

- `links`: once the post is published, add its live URL, `{"facebook": "...", "linkedin": "..."}`.
  The Facebook and LinkedIn icons on the image open these posts; with no URL the icon shows without a link.
  Buffer's `get_post` gives the URL as `externalLink` after the post is sent.
- `hidden: true`: for any image that shows or mentions Nabeeh, and for graphic-only or AI-illustrated images
  (cards, carousels, YouTube promos). The gallery shows only real photos from Academy activities, and nothing about Nabeeh.

## Caption text rules (Mazin, 17 Dec 2026)

- Hashtags: write plain `#tag` on every platform (LinkedIn, Facebook, Instagram). Never use LinkedIn's `{hashtag|#|...}` form: through Buffer it shows as raw text. Buffer turns plain `#tags` into real LinkedIn hashtags.
- Phone numbers and other Latin or number runs inside Arabic text: wrap them in LTR isolation, U+2066 before and U+2069 after, e.g. `للتواصل: \u2066054-878-8550\u2069` in Python. Otherwise RTL captions show the number reversed (8550-878-054).
