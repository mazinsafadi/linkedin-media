#!/usr/bin/env python3
"""Film a Nabeeh HTML film (a page exposing window.seek(t), window.SEGMENTS, window.DUR, window.READY).

usage:
  film.py stills PAGE.html OUTDIR t1,t2,...      # full-size PNG stills at those seconds, for checking
  film.py capture PAGE.html OUTDIR [seg,seg]    # one encoded file per segment (OUTDIR/<seg>.mp4)
  film.py join OUTDIR AUDIO.wav OUT.mp4         # concat the segments with -c copy, then add the sound
{{icon:NAME}} placeholders in the page are filled from lucide-static before filming.
Each segment is written to <seg>.part.mp4 and renamed only when ffmpeg exits 0.
"""
import base64, os, re, subprocess, sys, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from render_carousel import icon  # noqa: E402

FPS = 30
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-g", "60", "-keyint_min", "30", "-profile:v", "high", "-level", "4.0",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
       "-video_track_timescale", "15360", "-an"]
VF = "scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p"


def build(page):
    h = open(page, encoding="utf-8").read()
    h = re.sub(r"\{\{icon:([\w-]+)\}\}", lambda m: icon(m.group(1)), h)
    out = os.path.abspath(page).replace(".html", ".built.html")
    open(out, "w", encoding="utf-8").write(h)
    return out


def open_page(p, page):
    b = p.chromium.launch(args=["--force-color-profile=srgb", "--font-render-hinting=none", "--disable-lcd-text"])
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(f"file://{build(page)}")
    pg.wait_for_function("window.READY === true", timeout=20000)
    size = pg.evaluate("(() => { const s = document.querySelector('#stage'); return s ? [s.offsetWidth, s.offsetHeight] : [1080, 1350]; })()")
    if size != [1080, 1350]:
        pg.set_viewport_size({"width": size[0], "height": size[1]})   # e.g. 1080x1920 reels
    return b, pg, errs


def stills(page, outdir, times):
    os.makedirs(outdir, exist_ok=True)
    with sync_playwright() as p:
        b, pg, errs = open_page(p, page)
        for t in times:
            pg.evaluate("t => window.seek(t)", t)
            pg.screenshot(path=f"{outdir}/t{t:05.2f}.png")
        b.close()
    print("stills:", len(times), "errors:", errs)


def capture(page, outdir, only=None):
    os.makedirs(outdir, exist_ok=True)
    with sync_playwright() as p:
        b, pg, errs = open_page(p, page)
        segs = pg.evaluate("window.SEGMENTS")
        cdp = pg.context.new_cdp_session(pg)
        for name, t0, t1 in segs:
            if only and name not in only:
                continue
            f0, f1 = round(t0 * FPS), round(t1 * FPS)
            tmp, fin = f"{outdir}/{name}.part.mp4", f"{outdir}/{name}.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                                   "-c:v", "mjpeg", "-i", "-", "-vf", VF, *ENC, tmp], stdin=subprocess.PIPE)
            ts = time.time()
            for f in range(f0, f1):
                pg.evaluate("t => window.seek(t)", f / FPS)
                r = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 92})
                ff.stdin.write(base64.b64decode(r["data"]))
            ff.stdin.close()
            if ff.wait() != 0:
                sys.exit(f"{name}: ffmpeg failed")
            os.replace(tmp, fin)
            print(f"{name}: {f1 - f0} frames in {time.time() - ts:.1f}s", flush=True)
        b.close()
    print("errors:", errs)


def join(outdir, audio, out):
    segs = sorted(f for f in os.listdir(outdir) if re.fullmatch(r"a\d+\.mp4", f))
    lst = f"{outdir}/list.txt"
    open(lst, "w").write("".join(f"file '{os.path.abspath(os.path.join(outdir, s))}'\n" for s in segs))
    video = f"{outdir}/video.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video], check=True)
    tmp = out.replace(".mp4", ".part.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out)
    print("wrote", out, f"{os.path.getsize(out) / 1e6:.1f} MB")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        stills(sys.argv[2], sys.argv[3], [float(x) for x in sys.argv[4].split(",")])
    elif mode == "capture":
        capture(sys.argv[2], sys.argv[3], sys.argv[4].split(",") if len(sys.argv) > 4 else None)
    elif mode == "join":
        join(sys.argv[2], sys.argv[3], sys.argv[4])
