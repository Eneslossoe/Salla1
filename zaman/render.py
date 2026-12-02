# -*- coding: utf-8 -*-
"""Zaman Kırığı video üretim hattı.

Kullanım:
  python -m zaman.render pompeii            # uzun video (1920x1080)
  python -m zaman.render reels              # dikey reels (1080x1920)
  python -m zaman.render pompeii --stills   # her satırdan bir kare (kontrol için)
"""
import argparse
import bisect
import math
import os
import pickle
import subprocess
import sys
import time
from multiprocessing import Pool

import numpy as np
import skia

from . import core
from .core import OUT, C, P, clamp, ease, ease_out, back_out, text, text_width, wrap, rad_grad, path_from, lin_grad
from . import audio as A

ROOT = core.ROOT
FPS = 24
TD = 0.55  # geçiş süresi

PROJECTS = {
    "pompeii": dict(script="zaman.script_pompeii", scenes="zaman.scenes_pompeii", W=1920, H=1080,
                    out="output/pompeii_ms79_uzun.mp4", subs="long", badge="MS 79 · POMPEİİ"),
    "reels": dict(script="zaman.script_reels", scenes="zaman.scenes_reels", W=1080, H=1920,
                  out="output/pompeii_ms79_reels.mp4", subs="reels", badge=None),
}

# sahne türüne göre ortam sesleri: (ses, seviye, başlangıç satırı, bitiş satırı)  None = sahne sonu
BEDS = {
    "cold_open": [("birds", 0.5, -1, 3), ("crowd", 0.45, -1, 3), ("panic", 0.6, 3, 4), ("rumble", 0.9, 3, 4)],
    "city": [("crowd", 0.5, -1, 4), ("birds", 0.35, -1, 4)],
    "thermo": [("crowd", 0.6, -1, None), ("fire", 0.3, -1, None)],
    "bakery": [("fire", 0.55, -1, None), ("mill", 0.5, 1, None)],
    "vesuvius": [("birds", 0.45, -1, None), ("wind", 0.3, -1, None)],
    "quake62": [("rumble", 1.3, 1, 2), ("crowd", 0.4, 2, 4), ("rumble", 0.5, 4, None)],
    "date": [("wind", 0.25, 2, None)],
    "eruption": [("birds", 0.45, -1, 1), ("crowd", 0.45, -1, 2), ("rumble", 1.0, 1, None), ("panic", 0.6, 2, 3),
                 ("wind", 0.4, 3, None)],
    "pumice": [("pebbles", 0.9, -1, None), ("panic", 0.4, -1, 2), ("rumble", 0.5, -1, None)],
    "choice": [("pebbles", 0.4, -1, None), ("rumble", 0.35, -1, None)],
    "pliny": [("waves", 0.6, -1, 3), ("rumble", 0.3, -1, 3), ("waves", 0.5, 5, None)],
    "night": [("pebbles", 0.8, -1, 2), ("rumble", 0.7, -1, None), ("wind", 0.5, 2, None)],
    "flow": [("roar", 0.7, -1, 2), ("roar", 0.5, 2, 3), ("roar", 0.7, 3, 4), ("wind", 0.35, 5, None)],
    "verdict": [("wind", 0.25, -1, 1), ("birds", 0.3, 1, 2), ("pebbles", 0.4, 3, 4)],
    "rediscovery": [("birds", 0.35, -1, 2), ("dig", 0.7, 1, 2)],
    "today": [("birds", 0.4, -1, 1), ("crowd", 0.25, -1, 1)],
    # reels
    "r_hook": [("rumble", 0.6, -1, None)],
    "r_clock": [("rumble", 0.6, -1, None), ("pebbles", 0.5, -1, None)],
    "r_cta": [("wind", 0.3, -1, None)],
}
# satır başına tek seferlik efektler: (sahne türü, satır, gecikme, ses, seviye, süre)
HITS = [
    ("cold_open", 3, 0.0, "boom", 1.0, 2.5), ("eruption", 1, 0.0, "rumble", 1.2, 3.0),
    ("eruption", 1, 0.3, "bell", 0.6, 2.0),
    ("eruption", 2, 0.0, "boom", 1.4, 3.0), ("eruption", 2, 1.5, "boom", 0.8, 2.5),
    ("quake62", 1, 0.1, "crash", 1.0, 2.5), ("quake62", 1, 0.0, "boom", 0.8, 2.0),
    ("pumice", 4, 2.5, "crash", 0.9, 2.0), ("night", 2, 1.5, "boom", 0.9, 3.0),
    ("flow", 0, 0.0, "boom", 1.2, 3.0), ("flow", 4, 0.8, "riser", 0.8, 1.8),
    ("pliny", 6, 0.0, "scratch", 0.5, 2.0), ("pliny", 5, 0.5, "scratch", 0.4, 2.0),
    ("today", 3, 1.75, "click", 1.0, 0.2), ("bakery", 5, 0.9, "boom", 0.25, 0.8),
    ("r_clock", 0, 0.0, "bell", 0.5, 2.0), ("r_hook", 0, 1.5, "boom", 0.6, 2.5),
]
TRANS_SFX = {"crack": ("crack", 0.9, 0.7), "slide": ("whoosh", 0.8, 0.7), "flash": ("boom", 0.8, 2.0),
             "fade": ("whoosh", 0.25, 0.9)}


# ============================================================================ zaman çizelgesi
class Ctx:
    def __init__(self, t, dur, starts):
        self.t = t
        self.dur = dur
        self.starts = starts
        self.li = bisect.bisect_right(starts, t) - 1

    def start(self, i):
        if i < 0:
            return 0.0
        if i >= len(self.starts):
            return 1e9
        return self.starts[i]

    def k(self, i, d=0.5, delay=0.0):
        s = self.start(i) + delay
        if self.t < s:
            return 0.0
        return clamp((self.t - s) / max(d, 1e-3))

    def since(self, i):
        return self.t - self.start(i)

    def cam(self, keys, d=1.0):
        ks = sorted(keys)
        cands = [k for k in ks if k <= self.li]
        cur = cands[-1] if cands else ks[0]
        prev = [k for k in ks if k < cur]
        z2, x2, y2 = keys[cur]
        s = self.start(cur) if cur >= 0 else 0.0
        if prev and self.t >= s:
            z1, x1, y1 = keys[prev[-1]]
            u = ease((self.t - s) / d)
            z, fx, fy = z1 + (z2 - z1) * u, x1 + (x2 - x1) * u, y1 + (y2 - y1) * u
        else:
            z, fx, fy = z2, x2, y2
        z *= 1 + 0.012 * max(0.0, self.t - s)
        return z, fx, fy


def build_timeline(script, narrator, lead=0.6, gap=0.5, tail=0.9):
    scenes, T = [], 0.0
    narr = []
    for sc in script.SCENES:
        L = sc.get("lead", lead)
        tl = sc.get("tail", tail)
        starts, ends, marks = [], [], []
        t = L
        for i, ln in enumerate(sc["lines"]):
            a, m = narrator.line(ln)
            starts.append(t)
            ends.append(t + len(a) / A.SR)
            marks.append(m)
            narr.append((T + t, a))
            t += len(a) / A.SR + (gap if i < len(sc["lines"]) - 1 else 0.0)
        dur = t + tl
        d = dict(sc)
        d.update(start=T, dur=dur, starts=starts, ends=ends, marks=marks)
        scenes.append(d)
        T += dur
    return scenes, T, narr


def chunk_sentence(s, maxc):
    words = s.split()
    chunks, cur = [], []
    for w in words:
        if cur and len(" ".join(cur + [w])) > maxc:
            chunks.append(" ".join(cur))
            cur = []
        cur.append(w)
        if w[-1] in ",:;" and len(" ".join(cur)) > maxc * 0.45:
            chunks.append(" ".join(cur))
            cur = []
    if cur:
        if chunks and len(" ".join(cur)) < maxc * 0.25 and len(chunks[-1]) + len(" ".join(cur)) <= maxc * 1.2:
            chunks[-1] += " " + " ".join(cur)
        else:
            chunks.append(" ".join(cur))
    return chunks


def build_subs(scenes, maxc):
    subs = []
    for sc in scenes:
        for i, marks in enumerate(sc["marks"]):
            base = sc["start"] + sc["starts"][i]
            for (a, b, sent) in marks:
                ch = chunk_sentence(sent, maxc)
                tot = sum(len(x) + 4 for x in ch)
                t = base + a
                for x in ch:
                    d = (b - a) * (len(x) + 4) / tot
                    subs.append((t, t + d, x))
                    t += d
    # boşlukları kapat (kısa aralarda altyazı titremesin)
    out = []
    for j, (a, b, s) in enumerate(subs):
        if j + 1 < len(subs) and subs[j + 1][0] - b < 0.35:
            b = subs[j + 1][0]
        out.append((a, b, s))
    return out


# ============================================================================ çizim
class Renderer:
    def __init__(self, proj, scenes, total, subs):
        import importlib

        self.p = PROJECTS[proj]
        self.W, self.H = self.p["W"], self.p["H"]
        self.funcs = importlib.import_module(self.p["scenes"]).SCENE_FUNCS
        self.scenes = scenes
        self.starts = [s["start"] for s in scenes]
        self.total = total
        self.subs = subs
        self.sub_starts = [s[0] for s in subs]
        self.surf = skia.Surface(self.W, self.H)
        self.surfA = skia.Surface(self.W, self.H)
        self.surfB = skia.Surface(self.W, self.H)
        vs = skia.Surface(self.W, self.H)
        vc = vs.getCanvas()
        vc.clear(skia.ColorTRANSPARENT)
        r = math.hypot(self.W, self.H) / 2
        vc.drawRect(skia.Rect.MakeWH(self.W, self.H),
                    P(shader=rad_grad(self.W / 2, self.H / 2, r, [C("#000000", 0), C("#000000", 0), C("#000000", 95)],
                                      [0.0, 0.62, 1.0])))
        self.vignette = vs.makeImageSnapshot()

    def scene_idx(self, T):
        return max(0, min(len(self.scenes) - 1, bisect.bisect_right(self.starts, T) - 1))

    def draw_scene(self, c, i, t):
        sc = self.scenes[i]
        c.save()
        c.clear(C("#000000"))
        x = Ctx(t, sc["dur"], sc["starts"])
        x.scene = sc
        core.EVENT_SCENE = i
        self.funcs[sc["kind"]](c, self.W, self.H, x)
        c.restore()

    def frame(self, T, c=None):
        W, H = self.W, self.H
        c = c or self.surf.getCanvas()
        i = self.scene_idx(T)
        sc = self.scenes[i]
        t = T - sc["start"]
        tr = sc.get("trans", "fade")
        if i > 0 and t < TD and tr != "none":
            p = t / TD
            prev = self.scenes[i - 1]
            ca = self.surfA.getCanvas()
            self.draw_scene(ca, i - 1, prev["dur"] + t)
            imgA = self.surfA.makeImageSnapshot()
            cb = self.surfB.getCanvas()
            self.draw_scene(cb, i, t)
            imgB = self.surfB.makeImageSnapshot()
            self.compose(c, imgA, imgB, tr, p)
        else:
            self.draw_scene(c, i, t)
        c.drawImage(self.vignette, 0, 0)
        self.overlays(c, T, i, t)

    def compose(self, c, A_, B_, tr, p):
        W, H = self.W, self.H
        e = ease(p)
        if tr == "fade":
            c.drawImage(B_, 0, 0)
            pa = skia.Paint()
            pa.setAlphaf(1 - e)
            c.drawImage(A_, 0, 0, skia.SamplingOptions(), pa)
        elif tr == "slide":
            e = ease_out(p)
            c.drawImage(A_, -W * e, 0)
            c.drawImage(B_, W * (1 - e), 0)
            c.drawRect(skia.Rect.MakeXYWH(W * (1 - e) - 10, 0, 20, H), P("#fff3c4"))
        elif tr == "flash":
            if p < 0.35:
                c.drawImage(A_, 0, 0)
                c.drawRect(skia.Rect.MakeWH(W, H), P("#fff8e0", int(255 * p / 0.35)))
            else:
                c.drawImage(B_, 0, 0)
                c.drawRect(skia.Rect.MakeWH(W, H), P("#fff8e0", int(255 * (1 - (p - 0.35) / 0.65) ** 2)))
        elif tr == "crack":
            c.drawImage(B_, 0, 0)
            n = 9
            pts = []
            for k in range(n + 1):
                fx = k / n
                pts.append((W * fx, H * (0.5 + (0.12 if k % 2 else -0.1) * (1 if k % 3 else -0.6))))
            grow = clamp(p / 0.25)
            sep = ease(clamp((p - 0.2) / 0.8))
            top = path_from([(-10, -10)] + [(x_, y_) for x_, y_ in pts] + [(W + 10, -10)], True)
            bot = path_from([(-10, H + 10)] + [(x_, y_) for x_, y_ in pts] + [(W + 10, H + 10)], True)
            for path, dy, rot in ((top, -1, -1), (bot, 1, 1)):
                c.save()
                c.translate(0, dy * H * 0.62 * sep)
                c.rotate(rot * 4 * sep, W / 2, H / 2)
                c.clipPath(path, doAntiAlias=True)
                c.drawImage(A_, 0, 0)
                c.restore()
            if sep < 0.05:
                m = max(2, int((n + 1) * grow))
                c.drawPath(path_from(pts[:m], False), P("#fff3c4", stroke=14))
                c.drawPath(path_from(pts[:m], False), P(OUT, stroke=4))
        else:
            c.drawImage(B_, 0, 0)

    def overlays(self, c, T, i, t):
        W, H = self.W, self.H
        sc = self.scenes[i]
        badge = self.p.get("badge")
        if badge and sc["kind"] not in ("title", "cold_open"):
            import zaman.props as pr
            a = int(230 * clamp(t / 0.8)) if i > 0 else 230
            pr.badge(c, 28, 26, badge, 30, a=a)
        j = bisect.bisect_right(self.sub_starts, T) - 1
        if j >= 0:
            a, b, s = self.subs[j]
            if a <= T < b:
                if self.p["subs"] == "long":
                    self.sub_long(c, s, T - a)
                else:
                    self.sub_reels(c, s, T - a)

    def sub_long(self, c, s, dt):
        W, H = self.W, self.H
        size = 46
        lines = wrap(s, "black", size, W * 0.62)
        for k, ln in enumerate(lines):
            y = H - 62 - (len(lines) - 1 - k) * size * 1.22
            text(c, ln, W / 2, y, size, "#ffffff", "black", outline="#000000", ow=10)

    def sub_reels(self, c, s, dt):
        W, H = self.W, self.H
        size = 74
        k = back_out(clamp(dt / 0.18))
        lines = wrap(core.tr_upper(s), "title", size, W * 0.84)
        c.save()
        cy = H * 0.40
        c.translate(W / 2, cy)
        c.scale(0.85 + 0.15 * k, 0.85 + 0.15 * k)
        for n, ln in enumerate(lines):
            y = (n - (len(lines) - 1) / 2) * size * 1.15 + size * 0.36
            text(c, ln, 0, y, size, "#ffffff" if n % 2 == 0 else "#ffd24a", "title", outline="#000000", ow=16,
                 depth=6, depth_color="#000000")
        c.restore()


# ============================================================================ işçi süreçleri
_R = None


def _init_worker(proj, pkl):
    global _R
    with open(pkl, "rb") as f:
        scenes, total, subs = pickle.load(f)
    _R = Renderer(proj, scenes, total, subs)


def _render_range(args):
    f0, f1, out = args
    R = _R
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{R.W}x{R.H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-tune", "animation",
           "-pix_fmt", "yuv420p", "-threads", "2", out]
    pp = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        R.frame(f / FPS)
        pp.stdin.write(R.surf.makeImageSnapshot().toarray().tobytes())
    pp.stdin.close()
    pp.wait()
    return out


def collect_events(R, total, fps=12):
    """Hızlı ön geçiş: kartların/başlıkların ilk belirdiği anları topla (pop sesleri için)."""
    surf = skia.Surface(R.W // 8, R.H // 8)
    c = surf.getCanvas()
    core.EVENTS.clear()
    core.EVENT_SEEN.clear()
    n = int(total * fps)
    for f in range(n):
        T = f / fps
        core.EVENT_T = T
        c.save()
        c.scale(1 / 8, 1 / 8)
        i = R.scene_idx(T)
        R.draw_scene(c, i, T - R.scenes[i]["start"])
        c.restore()
    return list(core.EVENTS)


def build_audio(scenes, total, narr, events):
    n = int((total + 1.0) * A.SR)
    voice = np.zeros(n)
    for at, a in narr:
        i = int(at * A.SR)
        voice[i:i + len(a)] += a[: max(0, min(len(a), n - i))]
    pk = np.abs(voice).max()
    voice = voice / pk * 0.8
    # müzik
    music = np.zeros((n, 2))
    segs = []
    for sc in scenes:
        m = sc.get("music", "calm")
        if segs and segs[-1][2] == m:
            segs[-1][1] = sc["start"] + sc["dur"]
        else:
            segs.append([sc["start"], sc["start"] + sc["dur"], m])
    for a, b, m in segs:
        pre = 0.0 if m == "sting" else 0.8
        seg = A.music(m, b - a + pre + 1.5)
        L = len(seg)
        fade_in, fade_out = int(0.8 * A.SR), int(1.5 * A.SR)
        if m != "sting":
            seg[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
        seg[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
        A.add(music, seg, a - pre)
    # efektler
    fx = np.zeros((n, 2))
    for sc in scenes:
        st, ends = sc["start"], sc["start"] + sc["dur"]

        def lt(i):
            if i is None:
                return ends
            if i < 0:
                return st
            return st + sc["starts"][i] if i < len(sc["starts"]) else ends

        for name, vol, a, b in BEDS.get(sc["kind"], []):
            t0, t1 = lt(a), lt(b)
            if t1 - t0 < 0.3:
                continue
            y = A.sfx(name, t1 - t0 + 0.6, vol * 0.5)
            fl = min(len(y), int(0.6 * A.SR))
            y[:fl] *= np.linspace(0, 1, fl)
            y[-fl:] *= np.linspace(1, 0, fl)
            A.add(fx, A.stereo(y, 0.0), t0)
        for kind, li, d, name, vol, dur in HITS:
            if kind == sc["kind"] and li < len(sc["starts"]):
                A.add(fx, A.stereo(A.sfx(name, dur, vol * 0.6)), lt(li) + d)
        tr = sc.get("trans", "fade")
        if tr in TRANS_SFX and st > 0:
            name, vol, dur = TRANS_SFX[tr]
            A.add(fx, A.stereo(A.sfx(name, dur, vol * 0.5)), st - 0.15)
    for T, key in events:
        A.add(fx, A.stereo(A.sfx("pop", 0.25, 0.35), 0.0), T)
    return A.mix(voice, music, fx)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project", choices=list(PROJECTS))
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--only", default=None, help="sadece bu sahne id'si (stills)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--length-scale", type=float, default=0.95)
    ap.add_argument("--preview", type=float, default=None, help="ilk N saniye")
    ap.add_argument("--audio-only", action="store_true", help="görüntü parçalarını yeniden kullan, sadece sesi yeniden miksle")
    args = ap.parse_args()
    import importlib

    proj = PROJECTS[args.project]
    script = importlib.import_module(proj["script"])
    from .tts import Narrator

    narrator = Narrator(os.path.join(ROOT, "models/vits-piper-tr_TR-fettah-medium"),
                        os.path.join(ROOT, "build/tts_cache"), length_scale=args.length_scale)
    scenes, total, narr = build_timeline(script, narrator)
    subs = build_subs(scenes, 64 if proj["subs"] == "long" else 22)
    print(f"Toplam süre: {total:.1f} sn ({int(total // 60)}:{int(total % 60):02d}), sahne: {len(scenes)}")
    for s in scenes:
        print(f"  {s['id']:<12} {s['start']:7.1f}s  +{s['dur']:5.1f}s")
    build = os.path.join(ROOT, "build", args.project)
    os.makedirs(build, exist_ok=True)
    R = Renderer(args.project, scenes, total, subs)
    if args.stills:
        outd = os.path.join(build, "stills")
        os.makedirs(outd, exist_ok=True)
        for i, sc in enumerate(scenes):
            if args.only and sc["id"] != args.only:
                continue
            ts = [(sc["starts"][k] + sc["ends"][k]) / 2 for k in range(len(sc["starts"]))] or [sc["dur"] * 0.85]
            for k, t in enumerate(ts):
                R.frame(sc["start"] + t)
                R.surf.makeImageSnapshot().save(os.path.join(outd, f"{i:02d}_{sc['id']}_{k}.png"), skia.kPNG)
        print("stills ->", outd)
        return
    if args.preview:
        total = min(total, args.preview)
    t0 = time.time()
    events = collect_events(R, total)
    print(f"olaylar: {len(events)} ({time.time() - t0:.1f}s)")
    mixw = build_audio(scenes, total, narr, events)
    wav = os.path.join(build, "mix.wav")
    from scipy.io import wavfile

    wavfile.write(wav, A.SR, (np.clip(mixw[: int(total * A.SR)], -1, 1) * 32767).astype(np.int16))
    print(f"ses hazır ({time.time() - t0:.1f}s)")
    pkl = os.path.join(build, "timeline.pkl")
    with open(pkl, "wb") as f:
        pickle.dump((scenes, total, subs), f)
    nf = int(total * FPS)
    k = args.workers * 3
    bounds = [nf * j // k for j in range(k + 1)]
    jobs = [(bounds[j], bounds[j + 1], os.path.join(build, f"part_{j:03d}.mp4")) for j in range(k)]
    if args.audio_only and all(os.path.exists(o) for _, _, o in jobs):
        print("görüntü parçaları yeniden kullanılıyor")
    else:
        with Pool(args.workers, initializer=_init_worker, initargs=(args.project, pkl)) as pool:
            for j, out in enumerate(pool.imap(_render_range, jobs)):
                print(f"  parça {j + 1}/{k} ({time.time() - t0:.0f}s)", flush=True)
    lst = os.path.join(build, "parts.txt")
    with open(lst, "w") as f:
        for _, _, out in jobs:
            f.write(f"file '{out}'\n")
    final = os.path.join(ROOT, proj["out"])
    os.makedirs(os.path.dirname(final), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", final], check=True)
    srt = os.path.splitext(final)[0] + ".srt"
    with open(srt, "w", encoding="utf-8") as f:
        for n_, (a, b, s) in enumerate(subs, 1):
            def ts(x):
                return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(x * 1000 % 1000):03d}"
            f.write(f"{n_}\n{ts(a)} --> {ts(b)}\n{s}\n\n")
    print(f"BİTTİ: {final}  ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
