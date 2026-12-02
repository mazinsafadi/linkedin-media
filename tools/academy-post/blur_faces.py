#!/usr/bin/env python3
"""Blur every face, and any region you list, in a photo before it goes into the public media repo.

usage:
  python3 blur_faces.py IN OUT.jpg [--meta META.json] [--check CHECK.jpg] [--max 1600]

Mazin's rule: ALWAYS blur faces, children and adults, including small faces in the background,
faces in profile and faces on posters or photo boards. The media repo is public, so only the
blurred output may ever be committed, never the original.

Faces are found with the BlazeFace models that ship inside the face-detection-tflite package
(full-range, back-camera and short-range models, run on the whole image and on overlapping tiles
so small background faces are caught). Detectors still miss faces in profile, faces looking down
and faces partly hidden, so every photo needs a look: open the --check image, and for any face
without an outline add its box to "faces_manual" in META, then run again from the ORIGINAL photo.
Yellow dashed boxes in the check image are OpenCV suggestions that were NOT blurred: promote the
real faces among them to "faces_manual".

META.json is read and rewritten. Boxes are fractions of the image: [x0, y0, x1, y1].
  faces_manual  faces the detectors missed                          -> blurred
  redact        school names, crests, name tags, photo boards       -> blurred
  not_faces     detections to leave alone (a robot's eyes, a toy)   -> not blurred
  faces         written by this script: every face region blurred (kept across runs)
Other keys (objects, zones, people, notes) are kept unchanged.

setup (Python 3.10+):
  python3 -m venv venv-face && venv-face/bin/pip install opencv-python-headless pillow ai-edge-litert
  venv-face/bin/pip install --no-deps face-detection-tflite
"""
import argparse
import json
import os
import sys
import types

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps


def _fdlite():
    """face-detection-tflite imports tensorflow only for tf.lite.Interpreter: use LiteRT instead."""
    if not hasattr(np, "math"):  # the package still calls np.math, removed in NumPy 2
        import math
        np.math = math
    if "tensorflow" not in sys.modules:
        try:
            import tensorflow  # noqa: F401
        except ImportError:
            from ai_edge_litert.interpreter import Interpreter
            tf = types.ModuleType("tensorflow")
            tf.lite = types.SimpleNamespace(Interpreter=Interpreter)
            sys.modules["tensorflow"] = tf
    import fdlite.face_detection as fdm
    fdm.MIN_SCORE = 0.42
    return fdm.FaceDetection, fdm.FaceDetectionModel


def load_rgb(path):
    return np.array(ImageOps.exif_transpose(Image.open(path)).convert("RGB"))


def tile_boxes(W, H):
    yield (0, 0, W, H)
    for n in (2, 3, 4):
        tw, th = min(W, int(W / n * 1.45)), min(H, int(H / n * 1.45))
        for y in np.linspace(0, H - th, n).astype(int):
            for x in np.linspace(0, W - tw, n).astype(int):
                yield (int(x), int(y), int(x + tw), int(y + th))


def detect_blazeface(rgb):
    FaceDetection, M = _fdlite()
    models = [FaceDetection(model_type=M.FULL), FaceDetection(model_type=M.BACK_CAMERA),
              FaceDetection(model_type=M.SHORT)]
    H, W = rgb.shape[:2]
    out = []
    for x0, y0, x1, y1 in tile_boxes(W, H):
        crop = Image.fromarray(np.ascontiguousarray(rgb[y0:y1, x0:x1]))
        tw, th = x1 - x0, y1 - y0
        for mi, det in enumerate(models):
            for d in det(crop):
                b = d.bbox
                bx0, by0 = x0 + max(0.0, b.xmin) * tw, y0 + max(0.0, b.ymin) * th
                bx1, by1 = x0 + min(1.0, b.xmax) * tw, y0 + min(1.0, b.ymax) * th
                if bx1 - bx0 >= 10 and by1 - by0 >= 10:
                    out.append([bx0, by0, bx1, by1, float(d.score), mi])
    return out


def vote(dets):
    """Real faces score high and are found again on several tiles by several models; one-off
    low-score hits on hands, kits and the backs of heads are dropped."""
    groups = []
    for d in sorted(dets, key=lambda d: -d[4]):
        for g in groups:
            k = g[0]
            if iou(d, k) > 0.25 or center_in(d, k) or center_in(k, d):
                g.append(d)
                break
        else:
            groups.append([d])
    faces = []
    for g in groups:
        top, models = g[0], {d[5] for d in g}
        if top[4] >= 0.80 or (len(g) >= 3 and len(models) >= 2 and top[4] >= 0.66):
            faces.append(top[:5])
    return faces


def suggest_haar(rgb):
    """Extra candidates for review only (many false positives, so these are never blurred)."""
    gray = cv2.equalizeHist(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY))
    H, W = gray.shape
    mins = max(24, int(min(W, H) * 0.025))
    out = []
    for name in ("haarcascade_frontalface_alt2.xml", "haarcascade_profileface.xml"):
        cc = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, name))
        for flip in ((False, True) if "profile" in name else (False,)):
            g = cv2.flip(gray, 1) if flip else gray
            for x, y, w, h in cc.detectMultiScale(g, 1.08, 6, minSize=(mins, mins)):
                if flip:
                    x = W - x - w
                out.append([float(x), float(y), float(x + w), float(y + h), 0.0])
    return out


def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def center_in(a, b):
    cx, cy = (a[0] + a[2]) / 2, (a[1] + a[3]) / 2
    return b[0] <= cx <= b[2] and b[1] <= cy <= b[3]


def merge(dets):
    keep = []
    for d in sorted(dets, key=lambda d: -d[4]):
        if not any(iou(d, k) > 0.2 or center_in(d, k) or center_in(k, d) for k in keep):
            keep.append(d)
    return keep


def blur_region(rgb, box, face=True):
    """Irreversible blur: mosaic down to a few cells, then smooth, feathered into the photo."""
    H, W = rgb.shape[:2]
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if face:  # cover forehead, ears and chin as well
        x0, x1, y0, y1 = x0 - 0.28 * w, x1 + 0.28 * w, y0 - 0.38 * h, y1 + 0.22 * h
    else:
        x0, x1, y0, y1 = x0 - 0.05 * w, x1 + 0.05 * w, y0 - 0.05 * h, y1 + 0.05 * h
    X0, Y0 = max(0, int(x0)), max(0, int(y0))
    X1, Y1 = min(W, int(np.ceil(x1))), min(H, int(np.ceil(y1)))
    rw, rh = X1 - X0, Y1 - Y0
    if rw < 4 or rh < 4:
        return
    reg = rgb[Y0:Y1, X0:X1].astype(np.float32)
    cells = 7 if face else max(5, rw // 18)
    small = cv2.resize(reg, (cells, max(2, round(cells * rh / rw))), interpolation=cv2.INTER_AREA)
    soft = cv2.resize(small, (rw, rh), interpolation=cv2.INTER_CUBIC)
    soft = cv2.GaussianBlur(soft, (0, 0), max(2.0, min(rw, rh) / 8))
    mask = np.zeros((rh, rw), np.float32)
    if face:
        c = (int(round((x0 + x1) / 2 - X0)), int(round((y0 + y1) / 2 - Y0)))
        cv2.ellipse(mask, c, (int((x1 - x0) / 2), int((y1 - y0) / 2)), 0, 0, 360, 1.0, -1)
    else:
        mask[:] = 1.0
    mask = np.clip(cv2.GaussianBlur(mask, (0, 0), max(1.5, min(rw, rh) / 22)) * 1.35, 0, 1)
    out = reg * (1 - mask[..., None]) + soft * mask[..., None]
    rgb[Y0:Y1, X0:X1] = out.clip(0, 255).astype(np.uint8)


def check_image(rgb, regions, path, long_side=1100):
    im = Image.fromarray(rgb)
    s = long_side / max(im.size)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    d = ImageDraw.Draw(im, "RGBA")
    W, H = im.size
    try:
        font = ImageFont.load_default(size=18)
    except TypeError:
        font = ImageFont.load_default()
    for i in range(1, 10):
        x, y = W * i / 10, H * i / 10
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 80), width=1)
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 80), width=1)
        d.text((x + 3, 2), str(i), fill=(255, 255, 0, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0, 255))
        d.text((3, y + 2), str(i), fill=(255, 255, 0, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    colour = {"face": (255, 40, 40, 255), "manual": (255, 0, 255, 255), "redact": (255, 150, 0, 255),
              "suggest": (255, 255, 0, 255)}
    for i, (kind, b) in enumerate(regions):
        bb = [b[0] * W, b[1] * H, b[2] * W, b[3] * H]
        if kind in ("redact", "suggest"):
            d.rectangle(bb, outline=colour[kind], width=2 if kind == "suggest" else 3)
        else:
            d.ellipse(bb, outline=colour[kind], width=3)
        d.text((bb[2] + 2, bb[1] - 4), str(i), fill=colour[kind], font=font, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    im.save(path, quality=88)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--meta")
    ap.add_argument("--check")
    ap.add_argument("--max", type=int, default=1600)
    a = ap.parse_args()

    meta = {}
    if a.meta and os.path.isfile(a.meta):
        meta = json.load(open(a.meta, encoding="utf-8"))
    rgb = load_rgb(a.src)
    H, W = rgb.shape[:2]
    frac = lambda b: [round(b[0] / W, 4), round(b[1] / H, 4), round(b[2] / W, 4), round(b[3] / H, 4)]
    not_faces = meta.get("not_faces", [])
    keep_out = lambda f: not any(center_in(f, n) for n in not_faces)

    found = [f for f in (frac(d) for d in vote(detect_blazeface(rgb))) if keep_out(f)]
    manual = meta.get("faces_manual", [])
    faces = [f for f in meta.get("faces", []) if keep_out(f)]
    for f in found + manual:
        if not any(iou(f, g) > 0.3 or center_in(f, g) or center_in(g, f) for g in faces):
            faces.append(f)
    suggestions = []
    if a.check:
        for s in merge(suggest_haar(rgb)):
            f = frac(s)
            if keep_out(f) and not any(iou(f, g) > 0.1 or center_in(f, g) for g in faces):
                suggestions.append(f)

    scale = min(1.0, a.max / max(W, H))
    if scale < 1:
        rgb = np.array(Image.fromarray(rgb).resize((round(W * scale), round(H * scale)), Image.LANCZOS))
    H2, W2 = rgb.shape[:2]
    px = lambda f: [f[0] * W2, f[1] * H2, f[2] * W2, f[3] * H2]
    for f in faces:
        blur_region(rgb, px(f), face=True)
    for r in meta.get("redact", []):
        blur_region(rgb, px(r), face=False)
    Image.fromarray(rgb).save(a.dst, quality=93, subsampling=0, optimize=True)

    meta["size"] = [W2, H2]
    meta["faces"] = faces
    if a.meta:
        with open(a.meta, "w", encoding="utf-8") as fh:
            json.dump(meta, fh, ensure_ascii=False, indent=1)
    if a.check:
        manual_set = [m for m in manual]
        regions = [("manual" if any(iou(f, m) > 0.5 for m in manual_set) else "face", f) for f in faces]
        regions += [("redact", r) for r in meta.get("redact", [])] + [("suggest", s) for s in suggestions]
        check_image(rgb, regions, a.check)
    print(f"{os.path.basename(a.src)}: {len(found)} detected, {len(manual)} manual, {len(faces)} blurred, "
          f"{len(meta.get('redact', []))} redacted, {len(suggestions)} to review")


if __name__ == "__main__":
    main()
