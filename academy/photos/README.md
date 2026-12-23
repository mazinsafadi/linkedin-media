# AI Academy MENA photos

Photos from the Academy's programs, kept here as the base for post images
(see `tools/academy-post`).

**Rule from Mazin: always blur faces.** Every photo in this folder has every face blurred
(children and adults, background faces and faces in profile). School names and crests on
posters, photo boards and hoodies are blurred too. This repository is public, so only
blurred copies ever go in: run `tools/academy-post/blur_faces.py` on a new photo, look at
its check image, fix any miss, and commit the output only. Never commit an original.

Each photo has a `.json` note next to it:

- `faces`: every blurred face, as fractions of the image `[x0, y0, x1, y1]`. The image
  builder keeps every effect off these areas.
- `objects`: kits, robots and tablets in the photo, with English and Arabic labels and an
  icon, for the AI detection frames and holograms.
- `redact`, `faces_manual`, `not_faces`: the review notes used when blurring.

Use a photo that is not used yet, and add your use to this table in the same commit.

| File | Shows | Used in |
|---|---|---|
| `lab-wide-electronics.jpg` | Whole class around the electronics table | 2026-12-02: `academy-labs-en.jpg`, `academy-labs-electronics-facebook-ar.jpg` |
| `lab-wide-lego.jpg` | Students building LEGO WeDo robots at the tables | 2026-12-02: `academy-labs-ar.jpg`; 2026-12-20: `academy-first-ep14-facebook-ar.mp4` (level-1 card, LEGO tray); 2026-12-20: `academy-kids-build-linkedin-en.mp4` (LinkedIn video, English) |
| `group-circuit-board.jpg` | Group showing a light-sensor circuit | 2026-12-06: `academy-reel-team-light-facebook-ar.mp4` (video); 2026-12-21: `academy-kids-circuits-linkedin-en.mp4` (LinkedIn video, English) |
| `girls-circuit-board.jpg` | Three girls holding a light-sensor circuit | 2026-12-06: `academy-first-ep3-facebook-ar.mp4` (reel, level-1 card only); 2026-12-13: `academy-team-facebook-ar.jpg`; 2026-12-21: `academy-kids-circuits-linkedin-en.mp4` (LinkedIn video, English) |
| `girls-wedo-robot-tablet.jpg` | Girls with a LEGO robot and the build guide on a tablet | 2026-12-06: `academy-reel-tablet-robot-facebook-ar.mp4` (video); 2026-12-20: `academy-first-ep16-facebook-ar.mp4` (level-1 card, tablet only); 2026-12-20: `academy-kids-build-linkedin-en.mp4` (LinkedIn video, English); 2026-12-23: `instagram/2026-12-23/ig-d23-post.jpg` (Instagram, extra background blur) |
| `girls-sound-kit-show.jpg` | Three girls showing a sound-sensor kit | 2026-12-06: `academy-sound-facebook-ar.jpg`; 2026-12-20: `academy-inside-kit-facebook-ar.jpg`, `academy-first-ep15-facebook-ar.mp4` (level-1 card, hands only) |
| `girls-sound-kit-build.jpg` | Girls building a sound-sensor kit | 2026-12-13: `academy-debug-facebook-ar.jpg`; 2026-12-20: `academy-first-ep13-facebook-ar.mp4` (level-1 card, hands only) |
| `boys-electronics-table.jpg` | Boys working with electronics kits | 2026-12-06: `academy-reel-electronics-boys-facebook-ar.mp4` (video); 2026-12-13: `academy-first-ep8-facebook-ar.mp4` (level-1 card, hands only) |
| `boys-rangefinder-robot.jpg` | Boys with an ultrasonic rangefinder robot | 2026-12-06: `academy-rangefinder-facebook-ar.jpg`; 2026-12-20: `academy-quiz-range-facebook-ar.jpg` (quiz); 2026-12-20: `academy-kids-build-linkedin-en.mp4` (LinkedIn video, English); 2026-12-23: `instagram/2026-12-23/ig-d23-reel.mp4` (scene 2) |
| `girls-snap-circuit-table.jpg` | Girls building a snap circuit | 2026-12-06: `academy-snap-circuit-facebook-ar.jpg` |
| `lego-wedo-table.jpg` | LEGO WeDo tray and build guide on the table | 2026-12-13: `academy-imagine-facebook-ar.jpg`, `academy-first-ep9-facebook-ar.mp4` (level-1 card) |
| `lego-wedo-bins.jpg` | LEGO bins with students around | 2026-12-06: `academy-reel-lego-bins-facebook-ar.mp4` (video) |
| `lego-wedo-tablet.jpg` | LEGO WeDo tray and tablet, close up | 2026-12-06: `academy-reel-lego-tablet-facebook-ar.mp4` (video); 2026-12-13: `academy-first-ep10-facebook-ar.mp4` (level-1 card) |
| `circuit-light-sensor.jpg` | Light-sensor circuit close up (228 lux) | 2026-12-06: `academy-light-facebook-ar.jpg`; 2026-12-13: `academy-first-ep12-facebook-ar.mp4` (level-1 card); 2026-12-21: `academy-kids-circuits-linkedin-en.mp4` (LinkedIn video, English); 2026-12-23: `instagram/2026-12-23/ig-d23-reel.mp4` (scene 1) |
| `hands-sound-kit.jpg` | Hands wiring a sound-sensor kit | 2026-12-06: `academy-reel-sound-hands-facebook-ar.mp4` (video); 2026-12-13: `academy-first-ep11-facebook-ar.mp4` (level-1 card); 2026-12-21: `academy-kids-circuits-linkedin-en.mp4` (LinkedIn video, English) |
| `girl-wedo-robot-1.jpg` | Student holding her LEGO robot | 2026-12-06: `academy-reel-robot-girl-facebook-ar.mp4` (video) |
| `girl-wedo-robot-2.jpg` | Student holding her LEGO robot | 2026-12-13: `academy-myrobot-facebook-ar.jpg`; 2026-12-20: `academy-first-ep17-facebook-ar.mp4` (level-1 card, robot in hand); 2026-12-23: `instagram/2026-12-23/ig-d23-story.jpg` and Reel scene |
| `workshop-robotics.jpg` | Robotics workshop (from the Facebook page) | 2026-11-28: `academy-innovators-en.jpg`, `academy-innovators-facebook-ar.jpg` |
| `class-what-is-ai.jpg` | "What is AI?" class (from the Facebook page) | 2026-11-28: `academy-future-scientists-linkedin-ar.jpg`, `academy-future-scientists-facebook-ar.jpg` |
| `class-certificates.jpg` | Class with certificates (from the Facebook page) | 2026-12-06: `academy-certificates-facebook-ar.jpg`; 2026-12-20: `academy-kids-build-linkedin-en.mp4` (LinkedIn video, English) |
| `group-table.jpg` | Group around a robotics table (from the Facebook page) | 2026-12-20: `academy-team-table-facebook-ar.jpg` (new fb2 style; faces covered by emoji, listed as heads in fb2.py) |
| `teens-certificates.jpg` | Teens with certificates (from the Facebook page) | 2026-12-20: `academy-proud-facebook-ar.jpg` (new fb2 style; faces covered by emoji, listed as heads in fb2.py) |
| `pro-workshop-illustration.jpg` | Illustration (AI-generated, sent by Mazin on 9 Dec 2026) of a professional AI workshop; not a real Academy event, so captions and alt text call it an illustration | 2026-12-09: `academy-pro-training-linkedin-en.jpg` (wide), `academy-pro-teams-linkedin-en.jpg` (instructor side) |
