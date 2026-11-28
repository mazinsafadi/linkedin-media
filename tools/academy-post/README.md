# AI Academy MENA post images

`build.py` renders the Academy's 1080×1350 post images: a real group photo from the
Academy's Facebook page in a framed card, glowing icon badges around it, and a text
panel in the Academy look (navy `#0B1530`, teal `#2EE6C5`, amber `#FFB547`,
Space Grotesk + IBM Plex Sans Arabic).

## Run

```bash
npm install @fontsource/ibm-plex-sans-arabic @fontsource/space-grotesk @fontsource/ibm-plex-sans-hebrew lucide-static
pip install pillow playwright        # plus `playwright install chromium` if no browser is present
mkdir -p src out && cp logo.png src/logo.png
# put the photo(s) in src/ as <name>.png, then edit POSTS in build.py
python3 build.py all                 # writes out/academy-<post key>.jpg for every entry in POSTS
python3 build.py ar                  # or one post key
```

## Editing a post

Each entry in `POSTS` holds:

- `photo` / `top`: file in `src/` and the first source row of the card window (the card
  shows the photo's full width at 952×660).
- `nodes`: `(lucide icon, x, y, size, colour)`. Colours: `t` teal, `a` amber, `w` blue-white,
  `m` small dark mini. Keep badges on the card's top edge, the corners, the side margins
  (x≈35 or x≈1046 for minis) or beside the headline. Never put one over a person.
- `arcs`: `(from node, to node, bend)` dotted connectors. Negative bend curves up for a
  left-to-right arc and to the right for a top-to-bottom arc.
- `kicker`, `headline`, `body`, `foot_a`, `foot_b`: the text panel. `h1` sets the headline
  size in px for a long headline; `dir` is `ltr` or `rtl`.
- Arabic: wrap Latin words and phone numbers in `class="lat"`. A numeric range goes in
  `class="rng"` so it reads right to left (1–6 shows as 6–1, as on the Academy's flyer).

The script prints the text and footer boxes plus any badge/text collisions (`coll`) and
anything outside the 64 px margins (`over`). Both lists must be empty. Look at the
rendered JPG before using it.

## Getting a photo from the Facebook page

Only photos the Academy has already published, with many people in them, and only
ones where faces are already blurred or turned away. Open the photo in the Facebook
viewer (read only), show it at natural size in a full-window overlay, capture the
window in vertical steps and stitch the tiles by the known step. A photo is used once.
