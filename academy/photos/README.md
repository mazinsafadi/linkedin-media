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
| `lab-wide-lego.jpg` | Students building LEGO WeDo robots at the tables | 2026-12-02: `academy-labs-ar.jpg` |
| `group-circuit-board.jpg` | Group showing a light-sensor circuit | 2026-12-06: `academy-reel-team-light-facebook-ar.mp4` (video) |
| `girls-circuit-board.jpg` | Three girls holding a light-sensor circuit | 2026-12-06: `academy-first-ep3-facebook-ar.mp4` (reel, level-1 card only; not yet a post image) |
| `girls-wedo-robot-tablet.jpg` | Girls with a LEGO robot and the build guide on a tablet | 2026-12-06: `academy-reel-tablet-robot-facebook-ar.mp4` (video) |
| `girls-sound-kit-show.jpg` | Three girls showing a sound-sensor kit | 2026-12-06: `academy-sound-facebook-ar.jpg` |
| `girls-sound-kit-build.jpg` | Girls building a sound-sensor kit | not used yet |
| `boys-electronics-table.jpg` | Boys working with electronics kits | 2026-12-06: `academy-reel-electronics-boys-facebook-ar.mp4` (video) |
| `boys-rangefinder-robot.jpg` | Boys with an ultrasonic rangefinder robot | 2026-12-06: `academy-rangefinder-facebook-ar.jpg` |
| `girls-snap-circuit-table.jpg` | Girls building a snap circuit | 2026-12-06: `academy-snap-circuit-facebook-ar.jpg` |
| `lego-wedo-table.jpg` | LEGO WeDo tray and build guide on the table | not used yet |
| `lego-wedo-bins.jpg` | LEGO bins with students around | 2026-12-06: `academy-reel-lego-bins-facebook-ar.mp4` (video) |
| `lego-wedo-tablet.jpg` | LEGO WeDo tray and tablet, close up | 2026-12-06: `academy-reel-lego-tablet-facebook-ar.mp4` (video) |
| `circuit-light-sensor.jpg` | Light-sensor circuit close up (228 lux) | 2026-12-06: `academy-light-facebook-ar.jpg` |
| `hands-sound-kit.jpg` | Hands wiring a sound-sensor kit | 2026-12-06: `academy-reel-sound-hands-facebook-ar.mp4` (video) |
| `girl-wedo-robot-1.jpg` | Student holding her LEGO robot | 2026-12-06: `academy-reel-robot-girl-facebook-ar.mp4` (video) |
| `girl-wedo-robot-2.jpg` | Student holding her LEGO robot | not used yet |
| `workshop-robotics.jpg` | Robotics workshop (from the Facebook page) | 2026-11-28: `academy-innovators-en.jpg`, `academy-innovators-facebook-ar.jpg` |
| `class-what-is-ai.jpg` | "What is AI?" class (from the Facebook page) | 2026-11-28: `academy-future-scientists-linkedin-ar.jpg`, `academy-future-scientists-facebook-ar.jpg` |
| `class-certificates.jpg` | Class with certificates (from the Facebook page) | 2026-12-06: `academy-certificates-facebook-ar.jpg` |
| `group-table.jpg` | Group around a robotics table (from the Facebook page) | not used yet |
| `teens-certificates.jpg` | Teens with certificates (from the Facebook page) | not used yet |
| `pro-workshop-illustration.jpg` | Illustration (AI-generated, sent by Mazin on 9 Dec 2026) of a professional AI workshop; not a real Academy event, so captions and alt text call it an illustration | 2026-12-09: `academy-pro-training-linkedin-en.jpg` (wide), `academy-pro-teams-linkedin-en.jpg` (instructor side) |
