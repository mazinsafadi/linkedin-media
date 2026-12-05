# Nabeeh post builder

Carousels (LinkedIn document posts) and short films for the Nabeeh LinkedIn page, in the Nabeeh look:
background #05070d, text #f2f6ff, accent #37e6ff, muted #a3b3cc, Sora for Latin, Readex Pro for Arabic,
header "Nabeeh | نبيه" with the logo mark, footer "More than answers. It acts." and nabeehagent.ai.

Setup (once per session): `npm install` here (fonts and lucide-static icons), Python with playwright, pillow, img2pdf, numpy, scipy, and ffmpeg.

## Carousel (PDF document post)

    python3 render_carousel.py OUT.pdf            # all pages -> OUT.pdf + out/page-NN.png previews
    python3 render_carousel.py OUT.pdf --pages 3  # re-render one page to check it (PDF not written)

- `carousel.html` holds the pages, 1080x1350 each, one `<section class="slide">` per page. Placeholders filled by the
  script: `{{icon:NAME}}` (any lucide-static icon), `{{hdr:PILL TEXT}}`, `{{ftr:swipe}}` / `{{ftr:url}}`,
  `{{rings:CX,CY}}`, and the diagrams (`{{wave}}`, `{{netlines}}`, `{{netnodes}}`, `{{callwave}}`, `{{stars}}`,
  `{{flowlines}}`, `{{lanes}}`) defined in render_carousel.py. Copy it to a new file for a new carousel.
- The PDF is made from 2x JPEG pages, so text stays sharp on LinkedIn. Look at every page before using it.
- The first page doubles as the post thumbnail: save out/page-01.png as a JPG next to the PDF.

## Short film

    python3 film.py stills film_ar.html out/stills 3.2,10.9   # full-size stills to check before filming
    python3 film.py capture film_ar.html out/film_ar          # one encoded file per segment
    python3 audio_calls_first.py out/bed.wav                  # music bed with cues that follow the film
    python3 film.py join out/film_ar out/bed.wav FINAL.mp4    # concat with -c copy, then add the sound

- A film page exposes `window.seek(t)`, `window.SEGMENTS`, `window.DUR` and sets `window.READY`. Every frame is drawn
  from t, so crossfades live inside the page and segments join without re-encoding.
- Arabic films: `<div id="stage" dir="rtl">`; wrap Latin runs (slogan, URL, CRM) in `class="lat"` so their
  punctuation stays in place. Keep the slogan in English.
- Check stills at the busiest moments, then frames pulled from the finished MP4.

## Rules for anything made here

- Real production facts only; never invent numbers. Never name Nabeeh's clients.
- Illustrative screens (dashboards, request cards) carry labels and statuses only, no made-up figures.
