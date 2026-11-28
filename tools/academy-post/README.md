# AI Academy MENA post images

`build.py` renders the Academy's 1080×1350 post images: a real group photo from the
Academy's Facebook page in a framed card, glowing icon badges around it, and a text
panel in the Academy look (navy `#0B1530`, teal `#2EE6C5`, amber `#FFB547`,
Space Grotesk + IBM Plex Sans Arabic).

## Run

```bash
cd tools/academy-post
npm install                          # fonts and icons, from package.json
pip install pillow playwright        # plus `playwright install chromium` if no browser is present
python3 build.py all                 # writes out/academy-<post key>.jpg for every entry in POSTS
python3 build.py ar                  # or one post key
```

## Editing a post

Each entry in `POSTS` holds:

- `photo` / `top`: a file name from `academy/photos/` (no extension) and the first source
  row of the card window. The card shows the photo's full width at 952×660, so the window
  is `photo width × 660 / 952` rows tall; `top` is clamped to fit.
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

## Photos

`academy/photos/` holds the group photos and a table of which one was used when. Pick one
that has not been used and add the use to that table. A photo with many people works
best; check that no badge covers a person after choosing the crop.
