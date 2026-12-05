#!/usr/bin/env python3
"""Upbeat, playful track for the AI Academy MENA "from zero to hero" kids videos (hero.py, 22 s):
light beat, triangle bass, chiptune-style arpeggio, level-up blips, coins, whooshes, a hero fanfare.
usage: hero_audio.py <out.wav>"""
import sys
import numpy as np
from scipy.signal import fftconvolve, butter, sosfiltfilt
from scipy.io import wavfile

SR, DUR = 48000, 22.0
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(130000)
midi = lambda m: 440.0 * 2 ** ((m - 69) / 12)

LV = [3.0, 6.6, 10.2]; HERO, CTA = 13.8, 18.4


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


# ---------------------------------------------------------------- helpers for the playful layer
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def tone(m, dur, kind="square", amp=1.0, a=0.004, r=0.08):
    n = int(dur * SR); t = np.arange(n) / SR; f = mtof(m)
    if kind == "square":     # soft square: odd harmonics only, rolled off
        w = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 3, 5, 7))
    elif kind == "tri":
        w = sum(((-1) ** ((k - 1) // 2)) * np.sin(2 * np.pi * f * k * t) / (k * k) for k in (1, 3, 5, 7))
    else:
        w = np.sin(2 * np.pi * f * t)
    e = np.minimum(1, t / a) * np.exp(-t / max(r, 1e-3))
    return w * e * amp
def noise_hit(dur, amp, hp=1800, lp=9000, decay=0.06):
    n = int(dur * SR); t = np.arange(n) / SR
    w = rng.standard_normal(n) * np.exp(-t / decay)
    sos = butter(2, [hp, lp], btype="band", fs=SR, output="sos")
    return sosfiltfilt(sos, w) * amp
def whoosh(dur=0.45, amp=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    w = rng.standard_normal(n); out = np.zeros(n); seg = int(0.03 * SR)
    for i in range(0, n, seg):   # sweep the band upward
        f = 400 + 5000 * (i / n)
        sos = butter(2, [f, min(f * 2.2, 20000)], btype="band", fs=SR, output="sos")
        out[i:i + seg] = sosfiltfilt(sos, w[i:i + seg + 64])[:len(out[i:i + seg])] if i + seg + 64 <= n else 0
    return out * np.sin(np.pi * t / dur) * amp

# ---------------------------------------------------------------- pad (light)
padL, padR = np.zeros(N), np.zeros(N)
sections = [(0.0, LV[0], [48, 55, 60, 64, 67]), (LV[0], LV[1], [41, 53, 57, 60, 65]), (LV[1], LV[2], [43, 55, 59, 62, 67]),
            (LV[2], HERO, [45, 57, 60, 64, 69]), (HERO, CTA, [48, 55, 60, 64, 67, 72]), (CTA, DUR + 1, [41, 53, 57, 60, 65, 72])]
for i, (s0, s1, notes) in enumerate(sections):
    for j, m in enumerate(notes):
        l, r = pad_note(m, s0 - (0 if i == 0 else 0.15), s1 + 0.6, amp=0.8 if j else 0.5, a=0.25, r=0.9, bass=False)
        add(padL, padR, l, r)

# ---------------------------------------------------------------- beat, bass, arpeggio
BEAT = 0.5
arpL, arpR = np.zeros(N), np.zeros(N)
accL, accR = np.zeros(N), np.zeros(N)
lowL = np.zeros(N)
bass = np.zeros(N)
roots = [(LV[0], LV[1], 41), (LV[1], LV[2], 43), (LV[2], HERO, 45), (HERO, CTA, 48), (CTA, DUR, 41)]
tb = LV[0]
k = 0
while tb < DUR - 1.2:
    root = next(r for (a0, a1, r) in roots if a0 <= tb < a1)
    if k % 2 == 0:
        place(lowL, lowL, thump(0.9 if k % 4 == 0 else 0.6), tb, 1, 0)
    else:
        w = noise_hit(0.25, 0.5); place(accL, accR, w, tb, 0.9, 0.9)
    place(bass, bass, tone(root - 12 + (12 if k % 2 else 0), 0.42, "tri", 0.9, r=0.25), tb, 1, 0)
    tb += BEAT; k += 1
chords = [(0.6, LV[0], [72, 76, 79, 84]), (LV[0], LV[1], [65, 69, 72, 77]), (LV[1], LV[2], [67, 71, 74, 79]),
          (LV[2], HERO, [69, 72, 76, 81]), (HERO, CTA - 0.2, [72, 76, 79, 84])]
ta = 0.6; i = 0
pattern = [0, 1, 2, 3, 2, 1, 2, 3]
while ta < CTA - 0.3:
    notes = next(n for (a0, a1, n) in chords if a0 <= ta < a1)
    m = notes[pattern[i % 8]] + (12 if (i // 8) % 2 and ta > LV[0] else 0)
    vel = 0.5 if ta < LV[0] else (0.75 if i % 2 == 0 else 0.55)
    pan = 0.35 * np.sin(i * 1.3)
    place(arpL, arpR, tone(m, 0.2, "square", vel, r=0.07), ta, np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan)))
    ta += BEAT / 2; i += 1

# ---------------------------------------------------------------- effects
def chord_hit(t0, notes, amp, spread=0.012, decay=2.6):
    for j, m in enumerate(notes):
        pan = -0.5 + j / max(1, len(notes) - 1)
        place(accL, accR, bell(m, dur=2.6, decay=decay, bright=0.55) * amp, t0 + j * spread, np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan)))
chord_hit(0.08, [72, 76, 79, 84, 88], 0.55, spread=0.03)                  # title
place(lowL, lowL, thump(1.0), 0.07, 1, 0)
for t0 in LV:                                                            # level up: fast rising blips
    for j, m in enumerate((72, 76, 79, 84, 88)):
        place(arpL, arpR, tone(m, 0.12, "square", 0.9, r=0.06), t0 + j * 0.055, 0.7, 0.7)
    place(accL, accR, whoosh(0.45, 0.6), t0 + 0.12, 0.8, 0.8)
for t0 in [x + 2.8 for x in LV]:                                         # coin for each star
    place(arpL, arpR, tone(83, 0.08, "square", 0.8, r=0.05), t0, 0.7, 0.7)
    place(arpL, arpR, tone(88, 0.3, "square", 0.8, r=0.18), t0 + 0.08, 0.7, 0.7)
chord_hit(HERO, [60, 64, 67, 72, 76, 79, 84], 0.75, spread=0.025, decay=1.6)  # hero fanfare
place(lowL, lowL, thump(1.0), HERO, 1, 0)
for j in range(4):
    for kk, m in enumerate((72, 76, 79)):
        place(arpL, arpR, tone(m + 12 * (j == 3), 0.16, "square", 0.8, r=0.1), HERO + 0.25 + j * 0.25 + kk * 0.04, 0.7, 0.7)
for j in range(22):                                                      # sparkles over the confetti
    t0 = HERO + 0.8 + rng.random() * 2.6
    m = int(rng.choice([84, 88, 91, 96, 100]))
    pan = rng.uniform(-0.8, 0.8)
    place(accL, accR, bell(m, dur=1.0, decay=7, bright=0.7) * 0.18, t0, np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan)))
chord_hit(CTA, [53, 60, 65, 69, 72, 77], 0.6, spread=0.03, decay=1.8)     # call to action
place(lowL, lowL, thump(0.8), CTA, 1, 0)

# ---------------------------------------------------------------- reverb
def make_ir(seed, rt60=2.7, length=3.2):
    r = np.random.default_rng(seed); n = int(length * SR); tt = np.arange(n) / SR
    ir = r.standard_normal(n) * np.exp(-tt * (6.91 / rt60))
    ir[:int(0.012 * SR)] = 0
    sos = butter(2, [220, 5200], btype="band", fs=SR, output="sos")
    ir = sosfiltfilt(sos, ir)
    return ir / np.sqrt(np.sum(ir ** 2))

irL, irR = make_ir(11), make_ir(29)
sendL = 0.10 * padL + 0.25 * arpL + 0.45 * accL
sendR = 0.10 * padR + 0.25 * arpR + 0.45 * accR
wetL = fftconvolve(sendL, irL)[:N]; wetR = fftconvolve(sendR, irR)[:N]

# ---------------------------------------------------------------- mix
pk = lambda x: np.max(np.abs(x)) + 1e-9
padL, padR = padL / max(pk(padL), pk(padR)), padR / max(pk(padL), pk(padR))
g_arp = 1 / max(pk(arpL), pk(arpR)); g_acc = 1 / max(pk(accL), pk(accR)); g_wet = 1 / max(pk(wetL), pk(wetR))
low = lowL / pk(lowL)
bs = bass / pk(bass)
L = 0.26 * padL + 0.30 * arpL * g_arp + 0.40 * accL * g_acc + 0.20 * wetL * g_wet + 0.42 * low + 0.30 * bs
R = 0.26 * padR + 0.30 * arpR * g_arp + 0.40 * accR * g_acc + 0.20 * wetR * g_wet + 0.42 * low + 0.30 * bs

sos_hp = butter(2, 38, btype="high", fs=SR, output="sos")
L, R = sosfiltfilt(sos_hp, L), sosfiltfilt(sos_hp, R)
master = np.ones(N)
nf = int(0.35 * SR); master[:nf] = 0.5 - 0.5 * np.cos(np.pi * np.arange(nf) / nf)
no = int(1.4 * SR); master[N - no:] *= (0.5 + 0.5 * np.cos(np.pi * np.arange(no) / no)) ** 1.3
L *= master; R *= master
peak = max(pk(L), pk(R))
L, R = L / peak, R / peak
L, R = np.tanh(1.15 * L) / np.tanh(1.15), np.tanh(1.15 * R) / np.tanh(1.15)
gain = 10 ** (float(sys.argv[2]) / 20) if len(sys.argv) > 2 else 10 ** (-3.0 / 20)
out = np.stack([L, R], axis=1) * gain
wavfile.write(sys.argv[1], SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
rms = np.sqrt(np.mean(out ** 2))
print(f"wrote {sys.argv[1]}: {DUR}s peak={20 * np.log10(np.max(np.abs(out))):.2f} dBFS rms={20 * np.log10(rms):.2f} dBFS corrLR={np.corrcoef(L, R)[0, 1]:.2f}")
