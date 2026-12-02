#!/usr/bin/env python3
"""Plan the AI layer for a photo: shows the card window with the blurred heads (red, keep clear)
and the noted objects (teal), on a 10 x 10 grid of card fractions.
usage: plan.py PHOTO_NAME TOP OUT.jpg [ZOOM] [CX]"""
import sys
from PIL import Image, ImageDraw, ImageFont
import importlib.util, os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("b", os.path.join(HERE, "build.py"))
src = open(os.path.join(HERE, "build.py"), encoding="utf-8").read().replace("\nmain()\n", "\n")
b = importlib.util.module_from_spec(spec)
exec(compile(src, "build.py", "exec"), b.__dict__)

name, top, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
path = b.find_photo(name)
zoom = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
cxf = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
T = b.prep_photo(path, "/tmp/_plan.jpg", top, zoom=zoom, cx=cxf)
meta = b.photo_meta(path)
im = Image.open("/tmp/_plan.jpg").convert("RGB")
d = ImageDraw.Draw(im, "RGBA")
font = ImageFont.load_default(size=16)
W, H = im.size
for i in range(1, 10):
    d.line([(W * i / 10, 0), (W * i / 10, H)], fill=(255, 255, 255, 70))
    d.line([(0, H * i / 10), (W, H * i / 10)], fill=(255, 255, 255, 70))
    d.text((W * i / 10 + 2, 2), str(i), fill=(255, 255, 0), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((2, H * i / 10 + 2), str(i), fill=(255, 255, 0), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
for i, h in enumerate(b.head_boxes(T, meta)):
    d.rectangle(h, outline=(255, 40, 40, 255), width=3, fill=(255, 0, 0, 50))
    print(f"head{i}: card px {[round(v) for v in h]}")
for i, o in enumerate(meta.get("objects", [])):
    c = b.to_card(T, o["box"])
    d.rectangle(c, outline=(46, 230, 197, 255), width=3)
    d.text((c[0] + 3, c[1] + 3), f"obj{i} {o['en']}", fill=(46, 230, 197), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
    print(f"obj{i} {o['en']}: card px {[round(v) for v in c]}")
print("transform", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in T.items()})
im.save(out, quality=88)
