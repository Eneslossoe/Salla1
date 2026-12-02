# -*- coding: utf-8 -*-
"""Skia tabanlı çizim yardımcıları: renkler, şekiller, yazılar, easing, gürültü."""
import math
import os

import skia

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "#2a1a10"  # çizgi film kontur rengi

_TF = {}


def typeface(name):
    if name not in _TF:
        paths = {
            "title": os.path.join(ROOT, "assets/fonts/luckiest-guy.ttf"),
            "black": "/usr/share/fonts/opentype/inter/Inter-Black.otf",
            "bold": "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
            "semi": "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",
            "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        }
        _TF[name] = skia.Typeface.MakeFromFile(paths[name])
    return _TF[name]


# ---------------------------------------------------------------- renkler
def rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def C(h, a=255):
    if isinstance(h, int):
        return h
    if isinstance(h, tuple):
        r, g, b = h[:3]
        if len(h) == 4:
            a = h[3]
        return skia.ColorSetARGB(int(a), int(r), int(g), int(b))
    r, g, b = rgb(h)
    return skia.ColorSetARGB(int(max(0, min(255, a))), r, g, b)


def mix(h1, h2, t):
    t = max(0.0, min(1.0, t))
    a, b = rgb(h1), rgb(h2)
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shade(h, k):
    """k<0 koyulaştır, k>0 açıklaştır"""
    return mix(h, "#000000", -k) if k < 0 else mix(h, "#ffffff", k)


# ---------------------------------------------------------------- matematik
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, t):
    return a + (b - a) * t


def prog(t, a, b):
    """t'nin [a,b] aralığındaki 0..1 ilerlemesi"""
    if b <= a:
        return 1.0 if t >= b else 0.0
    return clamp((t - a) / (b - a))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in(t):
    t = clamp(t)
    return t ** 3


def back_out(t, s=1.70158):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def elastic_out(t):
    t = clamp(t)
    if t in (0, 1):
        return t
    return 2 ** (-10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi / 3)) + 1


def hash01(i, seed=0):
    x = math.sin(i * 127.1 + seed * 311.7) * 43758.5453
    return x - math.floor(x)


def noise1(x, seed=0):
    i = math.floor(x)
    f = x - i
    a, b = hash01(i, seed), hash01(i + 1, seed)
    u = f * f * (3 - 2 * f)
    return a + (b - a) * u


def fbm(x, seed=0):
    return 0.6 * noise1(x, seed) + 0.3 * noise1(x * 2.1, seed + 7) + 0.1 * noise1(x * 4.3, seed + 13)


# ---------------------------------------------------------------- boyalar
def P(color="#000000", a=255, stroke=0, shader=None, blur=0, cap="round", join="round", alpha=None):
    p = skia.Paint()
    p.setAntiAlias(True)
    p.setColor(C(color, a))
    if alpha is not None:
        p.setAlphaf(alpha)
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap({"round": skia.Paint.kRound_Cap, "butt": skia.Paint.kButt_Cap,
                        "square": skia.Paint.kSquare_Cap}[cap])
        p.setStrokeJoin({"round": skia.Paint.kRound_Join, "miter": skia.Paint.kMiter_Join}[join])
    if shader is not None:
        p.setShader(shader)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def lin_grad(x1, y1, x2, y2, cols, pos=None):
    return skia.GradientShader.MakeLinear([skia.Point(x1, y1), skia.Point(x2, y2)],
                                          [C(c) if not isinstance(c, int) else c for c in cols], pos)


def rad_grad(x, y, r, cols, pos=None):
    return skia.GradientShader.MakeRadial(skia.Point(x, y), max(r, 0.1),
                                          [C(c) if not isinstance(c, int) else c for c in cols], pos)


# ---------------------------------------------------------------- şekiller
def path_from(pts, close=True, smooth=False):
    p = skia.Path()
    if not pts:
        return p
    p.moveTo(*pts[0])
    if smooth and len(pts) > 2:
        n = len(pts)
        rng = range(n) if close else range(n - 1)
        for i in rng:
            p0 = pts[(i - 1) % n] if (close or i > 0) else pts[i]
            p1 = pts[i]
            p2 = pts[(i + 1) % n]
            p3 = pts[(i + 2) % n] if (close or i + 2 < n) else p2
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            p.cubicTo(*c1, *c2, *p2)
    else:
        for q in pts[1:]:
            p.lineTo(*q)
    if close:
        p.close()
    return p


def draw(c, path, fill=None, outline=OUT, ow=5, a=255, shader=None):
    if fill is not None or shader is not None:
        c.drawPath(path, P(fill or "#ffffff", a, shader=shader))
    if outline and ow:
        c.drawPath(path, P(outline, a, stroke=ow))


def circle(c, x, y, r, fill=None, outline=OUT, ow=5, a=255, shader=None):
    p = skia.Path()
    p.addCircle(x, y, max(r, 0.01))
    draw(c, p, fill, outline, ow, a, shader)


def ellipse(c, x, y, rx, ry, fill=None, outline=OUT, ow=5, a=255, shader=None):
    p = skia.Path()
    p.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry))
    draw(c, p, fill, outline, ow, a, shader)


def rect(c, x, y, w, h, fill=None, outline=OUT, ow=5, a=255, r=0, shader=None):
    p = skia.Path()
    rr = skia.Rect.MakeXYWH(x, y, w, h)
    if r:
        p.addRRect(skia.RRect.MakeRectXY(rr, r, r))
    else:
        p.addRect(rr)
    draw(c, p, fill, outline, ow, a, shader)


def poly(c, pts, fill=None, outline=OUT, ow=5, a=255, smooth=False, shader=None):
    draw(c, path_from(pts, True, smooth), fill, outline, ow, a, shader)


def line(c, x1, y1, x2, y2, color=OUT, w=5, a=255, cap="round"):
    c.drawLine(x1, y1, x2, y2, P(color, a, stroke=w, cap=cap))


def polyline(c, pts, color=OUT, w=5, a=255, smooth=False):
    c.drawPath(path_from(pts, False, smooth), P(color, a, stroke=w))


def limb(c, pts, color, w, ow=5, outline=OUT):
    """Konturlu kalın çizgi (kol/bacak)."""
    p = path_from(pts, False)
    if outline and ow:
        c.drawPath(p, P(outline, stroke=w + 2 * ow))
    c.drawPath(p, P(color, stroke=w))


# ---------------------------------------------------------------- yazı
def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def font(name, size):
    f = skia.Font(typeface(name), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


def text_width(s, name, size):
    return font(name, size).measureText(s)


def text(c, s, x, y, size, color="#ffffff", name="title", align="center", outline=None, ow=0,
         a=255, shadow=None, depth=0, depth_color="#000000", shader=None):
    """y = taban çizgisi. depth>0 ise alt-sağa 3B 'ekstrüzyon' çizer."""
    f = font(name, size)
    w = f.measureText(s)
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    if shadow:
        dx, dy, blur, sc = shadow
        c.drawString(s, x + dx, y + dy, f, P(sc, int(a * 0.6), blur=blur))
    if depth:
        for k in range(int(depth), 0, -1):
            if outline:
                c.drawString(s, x + k * 0.35, y + k, f, P(outline, a, stroke=ow))
            c.drawString(s, x + k * 0.35, y + k, f, P(depth_color, a))
    if outline and ow:
        c.drawString(s, x, y, f, P(outline, a, stroke=ow))
    p = P(color, a, shader=shader)
    c.drawString(s, x, y, f, p)
    return w


def wrap(s, name, size, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_width(t, name, size) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- kamera
class Cam:
    """canvas üzerinde odak noktası etrafında ölçek/pan."""

    def __init__(self, c, W, H, zoom=1.0, fx=None, fy=None, rot=0.0, shake=(0, 0)):
        self.c = c
        c.save()
        fx = W / 2 if fx is None else fx
        fy = H / 2 if fy is None else fy
        c.translate(W / 2 + shake[0], H / 2 + shake[1])
        if rot:
            c.rotate(rot)
        c.scale(zoom, zoom)
        c.translate(-fx, -fy)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.c.restore()


class Local:
    """translate+scale(+flip) bloğu"""

    def __init__(self, c, x, y, s=1.0, flip=False, rot=0.0):
        self.c = c
        c.save()
        c.translate(x, y)
        if rot:
            c.rotate(rot)
        c.scale(-s if flip else s, s)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.c.restore()


class alpha_layer:
    """with alpha_layer(c, 0.5): ...  -> içerik yarı saydam çizilir."""

    def __init__(self, c, alpha):
        self.c = c
        p = skia.Paint()
        p.setAlphaf(clamp(alpha))
        c.saveLayer(None, p)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.c.restore()


# ---------------------------------------------------------------- olay kaydı (pop sesleri için)
EVENTS = []
EVENT_SEEN = set()
EVENT_T = None
EVENT_SCENE = 0


def event(key, k):
    """Bir öğe ilk kez göründüğünde (k>0) zamanı kaydet. Sadece ön geçişte (EVENT_T ayarlıyken) çalışır."""
    if EVENT_T is None or k <= 0:
        return
    kk = (EVENT_SCENE, key)
    if kk not in EVENT_SEEN:
        EVENT_SEEN.add(kk)
        EVENTS.append((EVENT_T, key))
