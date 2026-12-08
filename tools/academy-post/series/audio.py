#!/usr/bin/env python3
"""Original score and voice mix for «المدرسة في عصر الذكاء الاصطناعي».

A warm, hopeful bed at 84 BPM (C - G - Am - Fadd9): stereo pads, a bell arpeggio, soft bass and pulse,
a riser into the first scene with a chord hit on the downbeat, and a resolving C chord on the end card.
Everything goes through a small hall reverb. With voice clips, each clip is levelled, placed at its scene
start + LEAD and the music ducks under it (about -9 dB). The master is set to -14 LUFS, peaks at -1.5 dBFS.

usage (normally called from series.py):
  audio.py OUT.wav TOTAL TITLE_END END_START [clip.mp3@t ...]
"""
import subprocess, sys
import numpy as np
import pyloudnorm as pyln
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
from scipy.ndimage import minimum_filter1d

SR = 48000
BPM = 84.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
midi = lambda m: 440.0 * 2 ** ((m - 69) / 12)
db = lambda x: 10 ** (x / 20)
PROG = [  # (bass, pad voicing) — the groove starts on C at the end of the title
    (36, [55, 60, 64, 67]),   # C
    (43, [55, 59, 62, 67]),   # G
    (45, [57, 60, 64, 69]),   # Am
    (41, [57, 60, 65, 67]),   # Fadd9
]
ARP = [0, 1, 2, 3, 13, 3, 2, 1]   # chord-tone indexes per eighth note (13 = tone 1 an octave up)


def ramp_env(n, a, r):
    e = np.ones(n)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na: e[:na] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    if nr: e[n - nr:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(nr) / nr)
    return e


def put(bus, w, t0, g=1.0):
    i0 = int(round(t0 * SR))
    if i0 >= len(bus) or i0 + len(w) <= 0: return
    a, b = max(0, i0), min(len(bus), i0 + len(w))
    bus[a:b] += w[a - i0:b - i0] * g


def pad(m, dur, rng, a=1.1, r=1.4):
    n = int(dur * SR); tt = np.arange(n) / SR; f = midi(m)
    w = np.zeros(n)
    for cents in (-8, 0, 7):
        ff = f * 2 ** (cents / 1200); ph = rng.uniform(0, 6.28)
        w += np.sin(2 * np.pi * ff * tt + ph) + .22 * np.sin(2 * np.pi * 2 * ff * tt + ph * .7) + .06 * np.sin(2 * np.pi * 3 * ff * tt + ph * .3)
    w *= 1 + .07 * np.sin(2 * np.pi * .23 * tt + rng.uniform(0, 6.28))
    return w * ramp_env(n, a, r) / (1 + f / 500.0) / 3


def bell(m, dur=2.0, decay=3.4, bright=.35):
    n = int(dur * SR); tt = np.arange(n) / SR; f = midi(m)
    w = (np.sin(2 * np.pi * f * tt) + bright * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 6)
         + .35 * bright * np.sin(2 * np.pi * 3.01 * f * tt) * np.exp(-tt * 12)) * np.exp(-tt * decay)
    w *= np.minimum(1, tt / .005); w[-800:] *= np.linspace(1, 0, 800)
    return w / (1 + f / 900.0)


def bassnote(m, dur):
    n = int(dur * SR); tt = np.arange(n) / SR; f = midi(m)
    w = np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * 2 * f * tt) + .08 * np.sin(2 * np.pi * 3 * f * tt)
    return w * ramp_env(n, .025, .45) * (.75 + .25 * np.exp(-tt * 1.5))


def kick(amp=1.0):
    n = int(.55 * SR); tt = np.arange(n) / SR
    f = 48 + 55 * np.exp(-tt * 20)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 8) * np.minimum(1, tt / .004)


def shaker(rng, amp=1.0):
    n = int(.08 * SR); tt = np.arange(n) / SR
    w = rng.standard_normal(n) * np.exp(-tt * 60) * np.minimum(1, tt / .008)
    return amp * sosfilt(butter(2, 7000, "hp", fs=SR, output="sos"), w)


def riser(dur, rng):
    n = int(dur * SR); tt = np.arange(n) / SR
    w = rng.standard_normal(n); out = np.zeros(n); step = int(.04 * SR)
    for i in range(0, n, step):
        fc = 350 * (14 ** (i / n))
        out[i:i + step] = sosfilt(butter(2, [fc * .7, min(fc * 1.4, SR / 2 - 100)], "bp", fs=SR, output="sos"), w[i:i + step])
    return out * (tt / dur) ** 2.2


def make_ir(seed, rt60=2.3, length=2.8):
    r = np.random.default_rng(seed); n = int(length * SR); tt = np.arange(n) / SR
    ir = r.standard_normal(n) * np.exp(-tt * (6.91 / rt60))
    ir[:int(.016 * SR)] = 0
    ir = sosfiltfilt(butter(2, [250, 5000], "band", fs=SR, output="sos"), ir)
    return ir / np.sqrt(np.sum(ir ** 2))


def rms(x):
    a = x[np.abs(x) > 1e-4]
    return np.sqrt(np.mean(a ** 2)) if len(a) else 1e-9


def score(total, title_end, end_start, seed=7):
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    B = {k: [np.zeros(n), np.zeros(n)] for k in ("pad", "bell", "low", "perc", "fx")}

    def st(bus, w, t, g=1.0, pan=0.0):
        put(B[bus][0], w, t, g * np.sqrt(.5 * (1 - pan)) * 1.414); put(B[bus][1], w, t, g * np.sqrt(.5 * (1 + pan)) * 1.414)

    t0 = title_end
    while t0 > 0: t0 -= BAR
    b = 0
    while True:
        tb = t0 + b * BAR
        if tb >= end_start - .05 or tb > total: break
        root, notes = PROG[int(round((tb - title_end) / BAR)) % 4]
        pd = min(BAR + 1.3, end_start + .7 - tb)
        for i, m in enumerate(notes):   # pads: separate phases per side for width
            st("pad", pad(m, pd, rng), tb, .5, -.6); st("pad", pad(m, pd, rng), tb, .5, .6)
        if tb >= title_end - .05:
            st("low", bassnote(root, min(BAR, end_start - tb) + .05), tb, 1.0)
            for k, idx in enumerate(ARP):
                tn = tb + k * BEAT / 2 + rng.normal(0, .004)
                if tn > end_start - .08: break
                m = (notes[idx - 12] + 12 if idx >= 12 else notes[idx]) + 12
                vel = (1.0 if k % 2 == 0 else .72) * rng.uniform(.88, 1.06)
                st("bell", bell(m, 1.6, 3.8), tn, vel, -.35 if k % 2 else .35)
            for k in (0, 2):
                if tb + k * BEAT < end_start - .1: st("low", kick(.8 if k == 0 else .55), tb + k * BEAT)
            for k in range(4):
                tn = tb + k * BEAT + BEAT / 2 + rng.normal(0, .005)
                if tn < end_start - .1: st("perc", shaker(rng, rng.uniform(.8, 1.0)), tn, 1.0, .25)
        b += 1
    # riser into the first scene, then a chord hit on the downbeat
    st("fx", riser(1.9, rng), title_end - 1.9)
    for j, m in enumerate((60, 64, 67, 72)):
        st("bell", bell(m + 12, 3.2, 1.6, .5), title_end + j * .012, 1.1, (-.4, .4, -.2, .2)[j])
    st("low", kick(1.0), title_end)
    # resolving C chord on the end card
    for j, m in enumerate((48, 55, 60, 64, 67, 72)):
        st("bell", bell(m + 12, 4.5, 1.1, .45), end_start + j * .02, .9, (-.5, .5, -.25, .25, -.1, .1)[j])
        st("pad", pad(m, total - end_start + .3, rng, a=.25, r=1.6), end_start, .55)
    st("low", bassnote(36, total - end_start), end_start, .8)
    st("low", kick(.9), end_start)

    # level each bus, then mix (dB = RMS while it plays)
    lvl = {"pad": -25, "bell": -25.5, "low": -27.5, "perc": -38, "fx": -31}
    for k, (L, R) in B.items():
        g = db(lvl[k]) / max(rms(L), rms(R)); B[k] = [L * g, R * g]
    irL, irR = make_ir(11), make_ir(29)
    send = {"pad": .35, "bell": .6, "fx": .5, "perc": .15, "low": 0}
    sL = sum(B[k][0] * send[k] for k in B); sR = sum(B[k][1] * send[k] for k in B)
    wL, wR = fftconvolve(sL, irL)[:n], fftconvolve(sR, irR)[:n]
    L = sum(B[k][0] for k in B) + .55 * wL
    R = sum(B[k][1] for k in B) + .55 * wR
    hp = butter(2, 35, "hp", fs=SR, output="sos")
    L, R = sosfiltfilt(hp, L), sosfiltfilt(hp, R)
    fade = np.ones(n); nf = int(1.3 * SR); fade[-nf:] = np.linspace(1, 0, nf) ** 1.6
    fi = np.ones(n); ni = int(.3 * SR); fi[:ni] = np.linspace(0, 1, ni)
    return L * fade * fi, R * fade * fi


def load_clip(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def limiter(L, R, ceiling, look=.004, rel=.08):
    peak = np.maximum(np.abs(L), np.abs(R))
    need = np.minimum(1.0, ceiling / np.maximum(peak, 1e-9))
    k = int(look * SR)
    g = minimum_filter1d(need, 2 * k + 1)          # start reducing before the peak arrives
    a = np.exp(-1 / (rel * SR))
    out = np.empty_like(g); cur = 1.0
    for i, v in enumerate(g):                       # instant attack, smooth release
        cur = v if v < cur else v + (cur - v) * a
        out[i] = cur
    return L * out, R * out


def mix(out, total, title_end, end_start, clips=()):
    L, R = score(total, title_end, end_start)
    n = len(L)
    vo = np.zeros(n)
    for path, t in clips:
        c = load_clip(path)
        put(vo, c * db(-19) / rms(c), t)            # every line at the same level
    if clips:
        env = np.abs(vo)
        k = int(.12 * SR); env = np.convolve(env, np.ones(k) / k, mode="same")
        act = np.clip(env / (db(-19) * .25), 0, 1)   # 0 = silence, 1 = speech
        a_up, a_dn = np.exp(-1 / (.06 * SR)), np.exp(-1 / (.35 * SR))
        sm = np.empty(n); cur = 0.0
        for i, v in enumerate(act):                  # fast duck, slow return
            cur = v + (cur - v) * (a_up if v > cur else a_dn); sm[i] = cur
        duck = 1 - (1 - db(-9)) * sm
        L, R = L * duck + vo, R * duck + vo
    meter = pyln.Meter(SR)
    gain = db(-14 - meter.integrated_loudness(np.stack([L, R], 1)))
    L, R = limiter(L * gain, R * gain, db(-1.5))
    st = np.stack([L, R], 1)
    wavfile.write(out, SR, (np.clip(st, -1, 1) * 32767).astype(np.int16))
    print("wrote", out, f"{total:.2f}s", "clips:", len(clips), f"loudness {meter.integrated_loudness(st):.1f} LUFS")


if __name__ == "__main__":
    out, total, te, es = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
    clips = [(a.rsplit("@", 1)[0], float(a.rsplit("@", 1)[1])) for a in sys.argv[5:]]
    mix(out, total, te, es, clips)
