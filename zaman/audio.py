# -*- coding: utf-8 -*-
"""Prosedürel müzik + ses efektleri + miks (tamamen numpy ile üretilir, harici ses dosyası yok)."""
import math

import numpy as np
from scipy.signal import butter, sosfilt, lfilter

SR = 44100
RNG = np.random.default_rng(79)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)


def env_adsr(n, a=0.01, d=0.1, s=0.7, r=0.2):
    e = np.ones(n) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = min(na, n)
    e[:na] = np.linspace(0, 1, na)
    nd = min(nd, n - na)
    e[na:na + nd] = np.linspace(1, s, nd)
    if nr and nr < n:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def noise(n):
    return RNG.standard_normal(n)


def stereo(x, pan=0.0):
    l = math.cos((pan + 1) * math.pi / 4)
    r = math.sin((pan + 1) * math.pi / 4)
    return np.stack([x * l, x * r], 1)


def add(buf, x, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    if i < 0:
        x = x[-i:]
        i = 0
    n = min(len(x), len(buf) - i)
    if x.ndim == 1:
        x = stereo(x)
    buf[i:i + n] += x[:n]


# ============================================================ enstrümanlar
def pluck(f, dur=1.6, decay=1.1, bright=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for h, a in ((1, 1.0), (2, 0.55 * bright), (3, 0.3 * bright), (4, 0.18 * bright), (5, 0.08 * bright)):
        y += a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (decay * (1 + 0.6 * h)))
    att = np.minimum(1, t / 0.004)
    return y * att * 0.35


def pad(freqs, dur, attack=1.5, release=1.5, bright=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.0, 0.13):
            ff = f * 2 ** (det / 12)
            for h in range(1, 6):
                y += (bright ** (h - 1)) / h * np.sin(2 * np.pi * ff * h * t + h * det * 10)
    y *= 1 / (len(freqs) * 3)
    e = np.minimum(1, t / attack) * np.minimum(1, (dur - t) / release)
    lfo = 1 + 0.08 * np.sin(2 * np.pi * 0.25 * t)
    return y * np.clip(e, 0, 1) * lfo * 0.35


def drum(kind="frame", vol=1.0):
    if kind == "frame":
        n = int(0.4 * SR)
        t = np.arange(n) / SR
        f = 95 * np.exp(-t * 18) + 55
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
        y += lp(noise(n), 1800) * np.exp(-t * 40) * 0.25
    elif kind == "taiko":
        n = int(1.2 * SR)
        t = np.arange(n) / SR
        f = 70 * np.exp(-t * 10) + 42
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5) * 1.3
        y += lp(noise(n), 600) * np.exp(-t * 14) * 0.6
    elif kind == "tick":
        n = int(0.08 * SR)
        t = np.arange(n) / SR
        y = hp(noise(n), 5000) * np.exp(-t * 70) * 0.35
    elif kind == "snare":
        n = int(0.3 * SR)
        t = np.arange(n) / SR
        y = bp(noise(n), 900, 6000) * np.exp(-t * 18) * 0.6 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * 0.4
    return y * vol


def bass_note(f, dur, vol=1.0, bright=0.35):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for h in range(1, 8):
        y += (bright ** (h - 1)) * np.sin(2 * np.pi * f * h * t) / h
    return y * np.exp(-t * 2.5) * np.minimum(1, t / 0.01) * vol * 0.5


# ============================================================ müzik ruh halleri
# D dorian / D minor
PROG_CALM = [[50, 57, 62, 65], [55, 59, 62, 67], [50, 57, 62, 65], [48, 55, 60, 64]]   # Dm G Dm C
PROG_MIN = [[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64], [45, 52, 57, 61]]    # Dm Bb C A
PROG_SAD = [[50, 57, 62, 65], [46, 53, 58, 62], [43, 50, 55, 58], [45, 52, 57, 60]]    # Dm Bb Gm Am


def music(mood, dur):
    n = int(dur * SR)
    out = np.zeros((n, 2))
    if mood == "calm":
        bpm, prog, vol = 92, PROG_CALM, 1.0
    elif mood in ("mystery",):
        bpm, prog, vol = 70, PROG_MIN, 0.9
    elif mood == "tension":
        bpm, prog, vol = 104, PROG_MIN, 1.0
    elif mood == "climax":
        bpm, prog, vol = 112, PROG_MIN, 1.15
    elif mood in ("sad", "outro"):
        bpm, prog, vol = 66, PROG_SAD if mood == "sad" else PROG_CALM, 0.9
    else:  # sting
        bpm, prog, vol = 90, PROG_MIN, 1.2
    beat = 60 / bpm
    bar = beat * 4
    if mood == "sting":
        add(out, stereo(drum("taiko", 1.6)), 0.0)
        add(out, stereo(drum("taiko", 1.2)), 0.45)
        add(out, stereo(pad([midi(m) for m in [38, 50, 57, 62, 65, 69]], min(dur, 4.8), 0.05, 2.5, 0.75) * 1.6), 0.0)
        rise = noise(int(1.0 * SR))
        rise = bp(rise, 2000, 9000) * np.linspace(0, 1, len(rise)) ** 2 * 0.25
        add(out, stereo(rise), 2.3)
        add(out, stereo(drum("taiko", 1.5)), 3.4)
        return out * vol
    nbars = int(dur / bar) + 2
    for b in range(nbars):
        t0 = b * bar
        if t0 > dur:
            break
        ch = prog[b % len(prog)]
        fr = [midi(m) for m in ch]
        # pad
        add(out, stereo(pad(fr, bar + 1.5, 0.8 if mood != "tension" else 0.3, 1.5,
                            0.45 if mood != "climax" else 0.65) * (0.8 if mood in ("calm",) else 1.0), 0), t0)
        if mood == "calm":
            # lir arpejleri
            pat = [0, 2, 1, 3, 2, 1, 3, 2]
            for i, p in enumerate(pat):
                f = fr[p] * 2
                add(out, stereo(pluck(f, 1.8, 1.4), 0.3 * (1 if i % 2 else -1)), t0 + i * beat / 2)
            for i in range(4):
                add(out, stereo(drum("frame", 0.55 if i in (0, 2) else 0.3)), t0 + i * beat)
                add(out, stereo(drum("tick", 0.5), 0.4), t0 + i * beat + beat / 2)
            add(out, stereo(bass_note(fr[0] / 2, bar, 0.7)), t0)
        elif mood == "mystery":
            for i, p in enumerate([3, 1, 2, 0]):
                add(out, stereo(pluck(fr[p] * 2, 2.6, 0.7, 0.6), -0.4 + 0.25 * i), t0 + i * beat + (beat / 2 if i % 2 else 0))
            add(out, stereo(bass_note(fr[0] / 2, bar, 0.5, 0.2)), t0)
            if b % 2 == 0:
                add(out, stereo(drum("frame", 0.4)), t0)
        elif mood in ("tension", "climax"):
            for i in range(8):
                f = fr[0] / 2 if i % 2 == 0 else fr[0]
                add(out, stereo(bass_note(f, beat / 2 * 0.9, 0.55, 0.5)), t0 + i * beat / 2)
            for i in range(4):
                add(out, stereo(drum("taiko", 0.7 if i == 0 else 0.35)), t0 + i * beat)
                if mood == "climax":
                    add(out, stereo(drum("snare", 0.35), 0.2), t0 + i * beat + beat / 2)
            for i in range(8):
                add(out, stereo(drum("tick", 0.6), 0.5), t0 + i * beat / 2 + beat / 4)
            if mood == "climax":
                add(out, stereo(pad([f * 2 for f in fr], beat * 1.2, 0.02, 0.6, 0.8) * 0.8), t0)
        elif mood in ("sad", "outro"):
            pat = [0, 2, 3, 1] if mood == "sad" else [0, 2, 1, 3]
            for i, p in enumerate(pat):
                add(out, stereo(pluck(fr[p] * 2, 3.5, 0.5, 0.5), -0.3 + 0.2 * i), t0 + i * beat)
            add(out, stereo(bass_note(fr[0] / 2, bar, 0.45, 0.2)), t0)
            if mood == "outro":
                for i in range(4):
                    add(out, stereo(drum("frame", 0.4 if i % 2 == 0 else 0.2)), t0 + i * beat)
    return out * vol * 0.5


# ============================================================ efektler
def sfx(name, dur=1.0, vol=1.0):
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    if name == "whoosh":
        x = noise(n)
        sweep = np.exp(-((t - dur * 0.55) / (dur * 0.28)) ** 2)
        y = bp(x, 400, 5000) * sweep * 0.5
    elif name == "crack":
        y = bp(noise(n), 1500, 9000) * np.exp(-t * 30) * 0.9
        y += sfx("whoosh", dur, 0.7)
        y[:200] += np.linspace(1, 0, 200)
    elif name == "pop":
        f = 520 + 480 * np.minimum(1, t / 0.05)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22) * 0.5
        y += hp(noise(n), 3000) * np.exp(-t * 120) * 0.3
    elif name == "boom":
        f = 55 * np.exp(-t * 2) + 28
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6) * 1.3
        y += lp(noise(n), 300) * np.exp(-t * 2.5) * 1.2
        y += bp(noise(n), 200, 3000) * np.exp(-t * 6) * 0.5
    elif name == "rumble":
        y = lp(noise(n), 90, 3) * 5
        y *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t + np.sin(2 * np.pi * 0.3 * t) * 2)
        y *= np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.8)
    elif name == "crash":
        y = np.zeros(n)
        for k in range(18):
            at = RNG.uniform(0, dur * 0.6)
            i = int(at * SR)
            m = min(n - i, int(0.25 * SR))
            tt = np.arange(m) / SR
            y[i:i + m] += bp(noise(m), RNG.uniform(200, 800), 4000) * np.exp(-tt * 20) * RNG.uniform(0.3, 1.0)
        y += lp(noise(n), 200) * np.exp(-t * 3) * 1.5
    elif name == "crowd":
        y = np.zeros(n)
        for v in range(7):
            syl = np.abs(np.sin(2 * np.pi * RNG.uniform(3, 5.5) * t + RNG.uniform(0, 6))) ** 2
            slow = 0.5 + 0.5 * np.sin(2 * np.pi * RNG.uniform(0.05, 0.2) * t + RNG.uniform(0, 6))
            f0 = RNG.uniform(500, 1400)
            y += bp(noise(n), f0 * 0.7, f0 * 1.6) * syl * slow
        y *= 0.12
    elif name == "panic":
        y = sfx("crowd", dur, 1.6)
        for k in range(int(dur * 1.2)):
            at = RNG.uniform(0, max(0.1, dur - 1))
            i = int(at * SR)
            m = min(n - i, int(0.6 * SR))
            tt = np.arange(m) / SR
            f = RNG.uniform(600, 1100) * (1 + 0.3 * tt)
            y[i:i + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.6) * 0.06
    elif name == "birds":
        y = np.zeros(n)
        for k in range(int(dur * 2.5)):
            at = RNG.uniform(0, max(0.1, dur - 0.3))
            i = int(at * SR)
            m = int(RNG.uniform(0.06, 0.16) * SR)
            m = min(m, n - i)
            tt = np.arange(m) / SR
            f0 = RNG.uniform(2500, 4500)
            f = f0 + RNG.choice([-1, 1]) * 1500 * tt / max(tt[-1], 1e-3) if m > 1 else np.array([f0])
            y[i:i + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / max(tt[-1], 1e-3)) * 0.12
    elif name == "fire":
        y = lp(noise(n), 1200) * 0.08
        idx = RNG.integers(0, n, int(dur * 25))
        for i in idx:
            m = min(300, n - i)
            y[i:i + m] += hp(noise(m), 2000) * np.exp(-np.arange(m) / 40) * RNG.uniform(0.2, 0.7)
    elif name == "mill":
        y = lp(noise(n), 400) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t)) * 0.5
    elif name == "pebbles":
        y = hp(noise(n), 800) * 0.05
        idx = RNG.integers(0, n, int(dur * 120))
        for i in idx:
            m = min(220, n - i)
            y[i:i + m] += bp(noise(m), 1500, 7000) * np.exp(-np.arange(m) / 30) * RNG.uniform(0.1, 0.5)
    elif name == "roar":
        y = lp(noise(n), 250, 2) * 2.0 + bp(noise(n), 250, 1500) * 0.4
        y *= np.minimum(1, t / max(0.1, dur * 0.6))
    elif name == "wind":
        y = bp(noise(n), 200, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.15 * t)) * 0.5
    elif name == "waves":
        y = lp(noise(n), 700) * (0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.12 * t)) ** 2) * 0.6
    elif name == "bell":
        y = np.zeros(n)
        for fr, a in ((880, 1), (1760 * 1.01, 0.4), (2640 * 1.03, 0.2), (660, 0.3)):
            y += a * np.sin(2 * np.pi * fr * t) * np.exp(-t * 2.2)
        y *= 0.25
    elif name == "click":
        y = hp(noise(n), 2000) * np.exp(-t * 300) * 0.8
    elif name == "scratch":
        y = bp(noise(n), 2500, 8000) * (np.abs(np.sin(2 * np.pi * 6 * t)) ** 4) * 0.25
    elif name == "dig":
        y = np.zeros(n)
        for k in range(int(dur * 0.9)):
            i = int((k + 0.3) / 0.9 * SR)
            if i >= n:
                break
            m = min(int(0.3 * SR), n - i)
            tt = np.arange(m) / SR
            y[i:i + m] += lp(noise(m), 1500) * np.exp(-tt * 15) * 0.6
    elif name == "riser":
        y = bp(noise(n), 1000, 8000) * (t / dur) ** 2 * 0.35
    else:
        y = np.zeros(n)
    y = np.asarray(y, dtype=np.float64)
    fade = min(n, int(0.02 * SR))
    if fade > 1:
        y[-fade:] *= np.linspace(1, 0, fade)
    return y * vol


# ============================================================ miks
def envelope(x, attack=0.03, release=0.35):
    a = np.abs(x)
    # hızlı RMS benzeri zarf
    win = int(0.02 * SR)
    cs = np.concatenate([[0.0], np.cumsum(a ** 2)])
    ma = (cs[win:] - cs[:-win]) / win
    a = np.sqrt(np.maximum(0, np.concatenate([np.full(win // 2, ma[0]), ma, np.full(len(a) - len(ma) - win // 2, ma[-1])])))
    ca = math.exp(-1 / (attack * SR))
    cr = math.exp(-1 / (release * SR))
    # tek kutuplu asimetrik takip (blok bazlı hızlandırılmış)
    out = np.empty_like(a)
    step = 64
    v = 0.0
    for i in range(0, len(a), step):
        m = a[i:i + step].max()
        c = ca ** step if m > v else cr ** step
        v = c * v + (1 - c) * m
        out[i:i + step] = v
    return out


def mix(narr, music_bus, sfx_bus, duck=0.72, music_gain=0.55, sfx_gain=0.8):
    env = envelope(narr)
    k = np.clip(env / 0.05, 0, 1)
    g = 1 - duck * k
    m = music_bus * (g[:, None] * music_gain)
    v = stereo(narr * 1.0)
    gs = 1 - 0.5 * k  # efektler de konuşma altında kısılır
    out = v + m + sfx_bus * (gs[:, None] * sfx_gain)
    peak = np.abs(out).max()
    if peak > 0.98:
        out = np.tanh(out / peak * 1.4) / math.tanh(1.4) * 0.97
    return out.astype(np.float32)
