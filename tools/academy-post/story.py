#!/usr/bin/env python3
"""Make a Facebook Page story (1080x1920, 9:16) from a 1080x1350 Academy post image.

The post image sits in the middle (y 285-1635), on the same navy background with a teal glow
and the circle motif, so the top band (page name and progress bar) and the bottom band (reply
bar) cover nothing important.

usage: story.py POST.jpg STORY.jpg"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
NAVY = (11, 21, 48)


def background():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    bg = np.ones((H, W, 3), np.float32) * np.array(NAVY, np.float32)
    for cx, cy, r, col, a in ((540, 300, 900, (46, 230, 197), 0.16), (540, 1640, 900, (46, 230, 197), 0.12),
                              (1000, 1800, 600, (255, 181, 71), 0.07)):
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        g = np.clip(1 - d, 0, 1) ** 2 * a
        bg = bg * (1 - g[..., None]) + np.array(col, np.float32) * g[..., None]
    im = Image.fromarray(bg.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for cx, cy in ((-120, 150), (1200, 1780)):
        for r in (300, 225, 150):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(24, 42, 87), width=3)
    return im


def main(src, dst):
    post = Image.open(src).convert("RGB")
    if post.size != (1080, 1350):
        post = post.resize((1080, 1350), Image.LANCZOS)
    im = background()
    # soft teal halo behind the post so it reads as a card on the canvas
    halo = Image.new("L", (W, H), 0)
    ImageDraw.Draw(halo).rounded_rectangle([30, 265, W - 30, 1655], radius=60, fill=90)
    halo = halo.filter(ImageFilter.GaussianBlur(40))
    im = Image.composite(Image.new("RGB", (W, H), (30, 110, 120)), im, halo)
    im.paste(post, (0, 285))
    # blend the post's top and bottom edges into the canvas
    a = np.asarray(im).astype(np.float32)
    base = np.asarray(background()).astype(np.float32)
    for y0, y1, up in ((285, 335, True), (1585, 1635, False)):
        for y in range(y0, y1):
            t = (y - y0) / (y1 - y0)
            w = t if up else 1 - t
            a[y] = a[y] * w + base[y] * (1 - w)
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(dst, quality=92, subsampling=0, optimize=True)
    print(dst, Image.open(dst).size)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
