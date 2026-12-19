#!/usr/bin/env python3
"""Music bed for a Nabeeh film from a cue file (same sound as audio_dashboard.py): warm pad that changes chord at
each scene, a light bell arpeggio, bell accents and low thumps on the cues, a D major resolve on the logo.
usage: audio_cues.py SPEC.json OUT.wav [gain_db]
SPEC: {"dur": 22.0, "scenes": [0, 5.2, ...], "logo": 19.6, "hits": [[t, [midi notes], amp], ...],
       "thumps": [[t, amp], ...], "ticks": [[t0, count, step], ...]}"""
import json, sys
import numpy as np
from scipy.signal import fftconvolve, butter, sosfiltfilt
from scipy.io import wavfile

SPEC = json.load(open(sys.argv[1]))
sys.argv = [sys.argv[0], sys.argv[2]] + sys.argv[3:]
SR, DUR = 48000, float(SPEC["dur"])
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(int(SPEC.get("seed", 40000)))
midi = lambda m: 440.0 * 2 ** ((m - 69) / 12)
T_LOGO = float(SPEC["logo"])

def env(t0, t1, a, r):
    e = np.zeros(N)
    i0, i1 = max(0, int(t0 * SR)), min(N, int(t1 * SR))
    if i1 <= i0:
        return e
    seg = np.ones(i1 - i0)
    na, nr = min(len(seg), int(a * SR)), min(len(seg), int(r * SR))
    seg[:na] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    seg[len(seg) - nr:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(nr) / nr)
    e[i0:i1] = seg
    return e


def pad_note(m, t0, t1, amp=1.0, a=1.9, r=2.8, bass=False):
    f = midi(m)
    e = env(t0, t1, a, r)
    L, R = np.zeros(N), np.zeros(N)
    voices = ((0, 0.0),) if bass else ((-6, -0.65), (0, 0.0), (7, 0.65))
    for cents, pan in voices:
        ff = f * 2 ** (cents / 1200)
        ph = rng.uniform(0, 2 * np.pi)
        w = np.sin(2 * np.pi * ff * t + ph)
        if bass:      # harmonics keep the root audible on small speakers
            w += 0.45 * np.sin(2 * np.pi * 2 * ff * t + 0.9 * ph) + 0.22 * np.sin(2 * np.pi * 3 * ff * t + 0.4 * ph)
        else:
            w += 0.34 * np.sin(2 * np.pi * 2 * ff * t + 1.7 * ph) + 0.14 * np.sin(2 * np.pi * 3 * ff * t + 0.6 * ph) + 0.05 * np.sin(2 * np.pi * 4 * ff * t + 0.3 * ph)
            w *= 1 + 0.10 * np.sin(2 * np.pi * (0.06 + 0.05 * rng.random()) * t + rng.uniform(0, 6.28))
        L += w * np.sqrt(0.5 * (1 - pan)); R += w * np.sqrt(0.5 * (1 + pan))
    g = amp * e / (1 + (f / 560.0) ** 1.1)
    return L * g, R * g


def add(busL, busR, sigL, sigR):
    busL += sigL; busR += sigR


def place(busL, busR, w, t0, gl, gr):
    i0 = int(t0 * SR)
    if i0 >= N:
        return
    n = min(len(w), N - i0)
    busL[i0:i0 + n] += w[:n] * gl; busR[i0:i0 + n] += w[:n] * gr


def bell(m, dur=1.8, decay=4.2, bright=0.45):
    f = midi(m); n = int(dur * SR); tt = np.arange(n) / SR
    w = (np.sin(2 * np.pi * f * tt)
         + bright * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 8)
         + 0.5 * bright * np.sin(2 * np.pi * 3.01 * f * tt) * np.exp(-tt * 13)
         + 0.12 * np.sin(2 * np.pi * 4.2 * f * tt) * np.exp(-tt * 20)) * np.exp(-tt * decay)
    w *= np.minimum(1, tt / 0.004)
    w[-480:] *= np.linspace(1, 0, 480)
    return w / (1 + (f / 900.0))


def thump(amp=1.0):
    n = int(1.1 * SR); tt = np.arange(n) / SR
    f = 41 + 48 * np.exp(-tt * 13)
    ph = 2 * np.pi * np.cumsum(f) / SR
    w = np.sin(ph) * np.exp(-tt * 5.0) * np.minimum(1, tt / 0.004)
    w[-480:] *= np.linspace(1, 0, 480)
    return amp * w

# ---------------------------------------------------------------- pad: one chord per scene, D major on the logo
PROG = [[38, 45, 50, 54, 57, 64], [31, 38, 43, 50, 54, 59, 62], [35, 42, 47, 54, 57, 62, 64], [33, 40, 45, 52, 57, 62, 64],
        [33, 40, 45, 52, 57, 61, 64], [31, 38, 43, 50, 54, 59, 62], [35, 42, 47, 54, 57, 62]]
ARP = [[62, 66, 69, 74, 76], [62, 67, 69, 71, 74], [62, 66, 69, 71, 76], [64, 69, 71, 74, 76], [64, 69, 71, 73, 76], [62, 67, 69, 71, 74], [62, 66, 69, 71, 74]]
bounds = [float(x) for x in SPEC["scenes"]] + [T_LOGO]
sections = [(bounds[i], bounds[i + 1], PROG[i % len(PROG)]) for i in range(len(bounds) - 1)]
sections.append((T_LOGO, DUR + 1.0, [38, 45, 50, 54, 57, 62, 66]))
arp_tones = [(bounds[i], bounds[i + 1], ARP[i % len(ARP)]) for i in range(len(bounds) - 1)] + [(T_LOGO, DUR + 1.0, ARP[0])]
padL, padR = np.zeros(N), np.zeros(N)
for i, (s0, s1, notes) in enumerate(sections):
    first = i == 0
    for j, m in enumerate(notes):
        l, r = pad_note(m, s0 - (0.0 if first else 0.7), s1 + 1.5, amp=1.0 if j else 0.62, a=1.2 if first else 1.6, r=2.4, bass=(j == 0))
        add(padL, padR, l, r)
        if j >= 3:
            l, r = pad_note(m + 12, s0 - (0.0 if first else 0.5), s1 + 1.3, amp=0.26, a=2.0, r=2.4)
            add(padL, padR, l, r)

# ---------------------------------------------------------------- bell arpeggio
arpL, arpR = np.zeros(N), np.zeros(N)
STEP = 60 / 96 / 2
contour = [0, 2, 1, 3, 2, 4, 3, 1]
k = 0
A0, A1 = 2.4, T_LOGO - 0.3
tt0 = A0
while tt0 < A1:
    tones = next(tn for (a0, a1, tn) in arp_tones if a0 <= tt0 < a1)
    bar_pos = k % 8
    rest = bar_pos in (5,) or (bar_pos == 7 and (k // 8) % 2 == 0)
    if not rest:
        m = tones[contour[bar_pos]] + (12 if (k // 8) % 4 == 3 and bar_pos in (2, 4) else 0)
        vel = (0.95 if bar_pos == 0 else 0.62 if bar_pos % 2 == 0 else 0.45) * (0.9 + 0.2 * rng.random())
        fade = min(1.0, (tt0 - A0) / 2.0) * min(1.0, (A1 + 0.2 - tt0) / 1.6)
        pan = 0.45 * np.sin(k * 1.9)
        w = bell(m, dur=1.4, decay=5.6, bright=0.35) * vel * fade
        place(arpL, arpR, w, tt0, np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan)))
    tt0 += STEP; k += 1
D = int(STEP * 1.5 * SR)
dl, dr = np.zeros(N), np.zeros(N)
src = 0.5 * (arpL + arpR)
for tap, (g, side) in enumerate([(0.36, 0), (0.22, 1), (0.13, 0), (0.07, 1)], start=1):
    sh = np.zeros(N); sh[tap * D:] = src[:N - tap * D] * g
    if side == 0: dl += sh
    else: dr += sh
arpL += dl; arpR += dr

# ---------------------------------------------------------------- accents from the cue file
accL, accR = np.zeros(N), np.zeros(N)
lowL = np.zeros(N)
def chord_hit(t0, notes, amp, spread=0.012, decay=2.6):
    for i, m in enumerate(notes):
        pan = -0.5 + i / max(1, len(notes) - 1)
        place(accL, accR, bell(m, dur=3.2, decay=decay, bright=0.5) * amp, t0 + i * spread, np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan)))
for h in SPEC.get("hits", []):
    chord_hit(float(h[0]), h[1], float(h[2]), decay=float(h[3]) if len(h) > 3 else 2.6)
for t0, n, step in SPEC.get("ticks", []):
    for i in range(int(n)):
        chord_hit(float(t0) + i * float(step), [76 + (0, 2, 4, 7, 9, 12, 14)[i % 7]], 0.12, decay=6.0)
for t0 in SPEC["scenes"][1:]:
    chord_hit(float(t0) + 0.1, [69, 76], 0.14)
for t0, a in SPEC.get("thumps", []):
    place(lowL, lowL, thump(float(a)), float(t0) - 0.01, 1, 0)
chord_hit(T_LOGO + 0.05, [62, 69, 74, 78, 81, 86], 0.55, spread=0.03, decay=1.7)
place(lowL, lowL, thump(0.9), T_LOGO + 0.04, 1, 0)

# ---------------------------------------------------------------- reverb
def make_ir(seed, rt60=2.7, length=3.2):
    r = np.random.default_rng(seed); n = int(length * SR); tt = np.arange(n) / SR
    ir = r.standard_normal(n) * np.exp(-tt * (6.91 / rt60))
    ir[:int(0.012 * SR)] = 0
    sos = butter(2, [220, 5200], btype="band", fs=SR, output="sos")
    ir = sosfiltfilt(sos, ir)
    return ir / np.sqrt(np.sum(ir ** 2))

irL, irR = make_ir(11), make_ir(29)
sendL = 0.20 * padL + 0.55 * arpL + 0.6 * accL
sendR = 0.20 * padR + 0.55 * arpR + 0.6 * accR
wetL = fftconvolve(sendL, irL)[:N]; wetR = fftconvolve(sendR, irR)[:N]

# ---------------------------------------------------------------- mix
pk = lambda x: np.max(np.abs(x)) + 1e-9
padL, padR = padL / max(pk(padL), pk(padR)), padR / max(pk(padL), pk(padR))
g_arp = 1 / max(pk(arpL), pk(arpR)); g_acc = 1 / max(pk(accL), pk(accR)); g_wet = 1 / max(pk(wetL), pk(wetR))
low = lowL / pk(lowL)
L = 0.50 * padL + 0.19 * arpL * g_arp + 0.36 * accL * g_acc + 0.36 * wetL * g_wet + 0.34 * low
R = 0.50 * padR + 0.19 * arpR * g_arp + 0.36 * accR * g_acc + 0.36 * wetR * g_wet + 0.34 * low

sos_hp = butter(2, 38, btype="high", fs=SR, output="sos")
L, R = sosfiltfilt(sos_hp, L), sosfiltfilt(sos_hp, R)
master = np.ones(N)
nf = int(0.35 * SR); master[:nf] = 0.5 - 0.5 * np.cos(np.pi * np.arange(nf) / nf)
no = int(2.2 * SR); master[N - no:] *= (0.5 + 0.5 * np.cos(np.pi * np.arange(no) / no)) ** 1.3
L *= master; R *= master
peak = max(pk(L), pk(R))
L, R = L / peak, R / peak
L, R = np.tanh(1.15 * L) / np.tanh(1.15), np.tanh(1.15 * R) / np.tanh(1.15)
gain = 10 ** (float(sys.argv[2]) / 20) if len(sys.argv) > 2 else 10 ** (-3.0 / 20)
out = np.stack([L, R], axis=1) * gain
wavfile.write(sys.argv[1], SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
rms = np.sqrt(np.mean(out ** 2))
print(f"wrote {sys.argv[1]}: {DUR}s peak={20 * np.log10(np.max(np.abs(out))):.2f} dBFS rms={20 * np.log10(rms):.2f} dBFS corrLR={np.corrcoef(L, R)[0, 1]:.2f}")
