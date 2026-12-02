# -*- coding: utf-8 -*-
"""Sahne objeleri: gökyüzü, Vezüv, patlama bulutu, evler, sokak, fırın, değirmen, harita, saat..."""
import math

import skia

from .core import (OUT, C, P, Local, circle, ellipse, rect, poly, line, draw, path_from, text, tr_upper,
                   lin_grad, rad_grad, hash01, noise1, fbm, mix, shade, clamp, lerp, ease, back_out,
                   text_width, wrap)


# ================================================================ gökyüzü & doğa
def sky(c, W, H, top="#5fb8ec", bottom="#d6f0ff", y0=0, y1=None):
    y1 = H if y1 is None else y1
    c.drawRect(skia.Rect.MakeLTRB(-W, y0 - H, 2 * W, y1 + H), P(shader=lin_grad(0, y0, 0, y1, [top, bottom])))


def sun(c, x, y, r, t=0.0, color="#ffd24a", glow=True):
    if glow:
        circle(c, x, y, r * 2.6, None, None, shader=rad_grad(x, y, r * 2.6, [C(color, 110), C(color, 0)]))
    c.save()
    c.translate(x, y)
    c.rotate(t * 8)
    for i in range(12):
        a = i * math.pi / 6
        line(c, math.cos(a) * r * 1.2, math.sin(a) * r * 1.2, math.cos(a) * r * 1.55, math.sin(a) * r * 1.55,
             color, r * 0.12)
    c.restore()
    circle(c, x, y, r, color, shade(color, -0.25), r * 0.08)


def cloud(c, x, y, s=1.0, color="#ffffff", a=255, outline=None):
    blobs = [(-70, 0, 42), (-25, -26, 55), (30, -18, 48), (72, 2, 38), (0, 8, 46)]
    if outline:
        for bx, by, r in blobs:
            circle(c, x + bx * s, y + by * s, (r + 4) * s, outline, None, a=a)
    for bx, by, r in blobs:
        circle(c, x + bx * s, y + by * s, r * s, color, None, a=a)
    for bx, by, r in blobs[:3]:
        circle(c, x + bx * s - r * 0.25 * s, y + by * s - r * 0.3 * s, r * 0.45 * s, "#ffffff", None, a=int(a * 0.5))


def clouds(c, W, t, y=160, n=5, speed=12, color="#ffffff", a=235, seed=1, s=1.0):
    for i in range(n):
        x = (hash01(i, seed) * (W + 600) + t * speed * (0.6 + hash01(i, seed + 1))) % (W + 600) - 300
        cloud(c, x, y + hash01(i, seed + 2) * 140, s * (0.7 + 0.6 * hash01(i, seed + 3)), color, a)


def hills(c, W, y, color, amp=60, seed=0, freq=0.004, x0=-200, x1=None):
    x1 = W + 200 if x1 is None else x1
    pts = [(x0, y + 1200)]
    x = x0
    while x <= x1:
        pts.append((x, y - amp * fbm(x * freq, seed)))
        x += 40
    pts.append((x1, y + 1200))
    poly(c, pts, color, OUT, 4, smooth=False)


def birds(c, W, t, n=4, y=220, seed=3, s=1.0, a=255):
    for i in range(n):
        x = (hash01(i, seed) * W + t * 60 * (0.8 + hash01(i, seed + 1) * 0.5)) % (W + 200) - 100
        yy = y + hash01(i, seed + 2) * 120 + 10 * math.sin(t * 2 + i)
        f = math.sin(t * 9 + i * 2) * 10 * s
        p = skia.Path()
        p.moveTo(x - 16 * s, yy - f)
        p.quadTo(x - 8 * s, yy - 6 * s, x, yy)
        p.quadTo(x + 8 * s, yy - 6 * s, x + 16 * s, yy - f)
        c.drawPath(p, P(OUT, a, stroke=4 * s))


# ================================================================ Vezüv
def mountain_path(x, by, w, h):
    pts = [(x - w * 0.62, by + 10), (x - w * 0.42, by - h * 0.28), (x - w * 0.25, by - h * 0.62),
           (x - w * 0.12, by - h * 0.94), (x - w * 0.04, by - h), (x + w * 0.06, by - h * 0.985),
           (x + w * 0.14, by - h * 0.9), (x + w * 0.27, by - h * 0.58), (x + w * 0.44, by - h * 0.25),
           (x + w * 0.64, by + 10)]
    return path_from(pts, True, True)


def vesuvius(c, x, by, w, h, t=0.0, burnt=0.0, glow=0.0, smoke=0.0, vines=True, ash=0.0):
    mp = mountain_path(x, by, w, h)
    g1, g2 = mix("#78a948", "#6b625a", burnt), mix("#4f7a2e", "#4a433d", burnt)
    c.drawPath(mp, P(shader=lin_grad(0, by - h, 0, by, [mix("#8c7a62", "#5a524c", burnt), g1, g2],
                                     [0.0, 0.35, 1.0])))
    c.save()
    c.clipPath(mp, doAntiAlias=True)
    # gölge tarafı
    poly(c, [(x + w * 0.02, by - h * 1.1), (x + w * 0.8, by + 20), (x + w * 0.15, by + 20)], "#000000", None,
         a=40)
    # kaya şapka
    poly(c, [(x - w * 0.3, by - h * 0.7), (x - w * 0.15, by - h * 0.78), (x, by - h * 0.74),
             (x + w * 0.16, by - h * 0.8), (x + w * 0.32, by - h * 0.66), (x + w * 0.3, by - h * 1.2),
             (x - w * 0.3, by - h * 1.2)], mix("#8c7a62", "#4f4842", burnt), None, smooth=True)
    if vines and burnt < 0.9:
        a = int(220 * (1 - burnt))
        for row in range(7):
            yy = by - h * (0.08 + row * 0.075)
            half = w * (0.6 - row * 0.05)
            n = int(half * 2 / 26)
            for k in range(n):
                xx = x - half + k * 26 + (row % 2) * 13
                circle(c, xx, yy, 6, "#3e6b25", None, a=a)
                circle(c, xx - 2, yy - 2, 2.5, "#9b4f96", None, a=a)
    if ash > 0:
        c.drawRect(skia.Rect.MakeLTRB(x - w, by - h * 1.2, x + w, by + 20), P("#8f8984", int(200 * ash)))
    c.restore()
    c.drawPath(mp, P(OUT, stroke=6))
    if glow > 0:
        gx, gy = x + w * 0.01, by - h * 0.99
        circle(c, gx, gy, w * 0.18, None, None,
               shader=rad_grad(gx, gy, w * 0.18, [C("#ffb347", int(230 * glow)), C("#ff5a1f", int(120 * glow)),
                                                  C("#ff5a1f", 0)]))
    if smoke > 0:
        for i in range(6):
            f = ((t * 0.25 + i / 6) % 1.0)
            sx = x + w * 0.01 + f * w * 0.25 + math.sin(t + i) * 10
            sy = by - h - f * h * 0.6
            circle(c, sx, sy, (20 + 50 * f) * (w / 900), "#d9d4cf", None, a=int(200 * smoke * (1 - f)))


def eruption(c, x, vy, height, t, grow=1.0, s=1.0, collapse=0.0, glow=1.0, lightning=True, dark=0.0):
    """Plinius tipi patlama sütunu (çam ağacı biçimli)."""
    if grow <= 0:
        return
    top = vy - height * grow
    puffs = []
    n = 24
    spacing = height / n
    off = (t * 90 * s) % spacing
    for i in range(n + 1):
        d = i * spacing + off
        if d > height * grow:
            break
        f = d / height
        r = (38 + 120 * f ** 0.8) * s * (1 + 0.07 * math.sin(t * 1.7 + i * 1.3))
        xx = x + (fbm(i * 0.5 + t * 0.2, 4) - 0.5) * 60 * s * f + f * 30 * s
        puffs.append((xx, vy - d, r, f))
    # şemsiye (çam tepesi)
    if grow > 0.55:
        u = clamp((grow - 0.55) / 0.45)
        for k in range(15):
            side = -1 if k % 2 else 1
            spread = (k // 2 + 1) / 8
            xx = x + 40 * s + side * spread * 520 * s * u + 18 * math.sin(t * 0.6 + k)
            yy = top + 30 * s + spread * 60 * s * u + 10 * math.sin(t * 0.8 + k * 2)
            r = (150 - 50 * spread) * s * (0.6 + 0.4 * u)
            puffs.append((xx + (u * 120 * s), yy, r, 1.0))
        puffs.append((x + 30 * s, top, 190 * s, 1.0))
    if collapse > 0:
        puffs = [(px, py + collapse * (vy - py) * 0.55, pr * (1 + collapse * 0.4), f) for px, py, pr, f in puffs]
    base_col = mix("#8a827c", "#4d4643", dark)
    for px, py, pr, f in puffs:
        circle(c, px, py, pr + 6 * s, OUT, None)
    for px, py, pr, f in puffs:
        col = mix(mix("#5b4d45", base_col, clamp(f * 3)), "#b3aca6", f * 0.5 * (1 - dark))
        circle(c, px, py, pr, col, None)
    for px, py, pr, f in puffs:
        col = mix("#c9c2bb", "#7c746f", dark)
        circle(c, px - pr * 0.28, py - pr * 0.3, pr * 0.42, col, None, a=110)
    # menfez parıltısı
    if glow > 0:
        circle(c, x, vy, 160 * s, None, None,
               shader=rad_grad(x, vy, 160 * s, [C("#ffd27a", int(255 * glow)), C("#ff6a1f", int(160 * glow)),
                                                C("#ff3d00", 0)]))
        for i in range(10):
            f = (t * 1.3 + i / 10) % 1.0
            ex = x + (hash01(i, 9) - 0.5) * 220 * s * f
            ey = vy - f * 260 * s + 120 * s * f * f
            circle(c, ex, ey, 7 * s * (1 - f) + 2, "#ffb347", None, a=int(255 * (1 - f)))
    if lightning:
        k = math.floor(t * 2.3)
        if hash01(k, 77) > 0.62 and (t * 2.3 - k) < 0.35:
            lx = x + (hash01(k, 78) - 0.5) * 300 * s
            ly = vy - height * grow * (0.35 + 0.4 * hash01(k, 79))
            pts = [(lx, ly)]
            for j in range(6):
                lx += (hash01(k * 10 + j, 80) - 0.5) * 70 * s
                ly += 40 * s
                pts.append((lx, ly))
            c.drawPath(path_from(pts, False), P("#fff6b0", stroke=10 * s, blur=6))
            c.drawPath(path_from(pts, False), P("#ffffff", stroke=4 * s))


def pumice(c, W, H, t, density=1.0, seed=5, size=1.0, wind=0.3, speed=1.0, color="#cfc8bf", a=255):
    n = int(220 * density)
    for i in range(n):
        sp = (420 + 380 * hash01(i, seed + 1)) * speed
        y = (hash01(i, seed + 2) * (H + 80) + t * sp) % (H + 80) - 40
        x = (hash01(i, seed) * (W + 400) + y * wind) % (W + 400) - 200
        r = (3 + 7 * hash01(i, seed + 3)) * size
        col = color if hash01(i, seed + 4) > 0.35 else "#9c958d"
        ellipse(c, x, y, r, r * 0.85, col, OUT if r > 6 else None, 2, a=a)


def ash_ground(c, W, y, depth, color="#a49d96", seed=2, a=255):
    if depth <= 0:
        return
    pts = [(-200, y + 600)]
    for x in range(-200, W + 240, 40):
        pts.append((x, y - depth - 10 * fbm(x * 0.01, seed)))
    pts.append((W + 200, y + 600))
    poly(c, pts, color, OUT, 4, a=a, smooth=True)
    for i in range(40):
        circle(c, hash01(i, seed) * W, y - depth * hash01(i, seed + 1) * 0.9 + 6, 4 + 5 * hash01(i, seed + 2),
               "#8a837c", None, a=a)


def smoke_puffs(c, x, y, t, n=6, s=1.0, color="#d8d2cc", rise=120, a=200, seed=0):
    for i in range(n):
        f = (t * 0.35 + i / n + hash01(i, seed)) % 1.0
        circle(c, x + math.sin(t + i * 1.7) * 14 * s + f * 30 * s, y - f * rise * s, (14 + 34 * f) * s, color,
               None, a=int(a * (1 - f)))


def pyroclastic(c, W, H, front, t, ground_y, s=1.0, from_left=True, glow=1.0):
    """Ekrana soldan (veya sağdan) gelen kızgın kül çığı. front = önün x konumu."""
    puffs = []
    for i in range(40):
        yy = ground_y - (i / 40) * H * 1.05
        r = (110 + 70 * hash01(i, 41)) * s
        bulge = (fbm(i * 0.3 + t * 0.8, 42) - 0.5) * 160 * s
        xx = front + bulge - r * 0.3 if from_left else front - bulge + r * 0.3
        puffs.append((xx, yy + math.sin(t * 2 + i) * 10, r))
    body = skia.Path()
    if from_left:
        body.addRect(skia.Rect.MakeLTRB(-W, -H, front, H * 2))
    else:
        body.addRect(skia.Rect.MakeLTRB(front, -H, W * 2, H * 2))
    for px, py, pr in puffs:
        circle(c, px, py, pr + 7 * s, OUT, None)
    c.drawPath(body, P(OUT))
    shader = lin_grad(0, ground_y - H, 0, ground_y, ["#3b3431", "#6b5a50", "#a0552a"])
    c.drawPath(body, P(shader=shader))
    for px, py, pr in puffs:
        circle(c, px, py, pr, None, None, shader=shader)
    for px, py, pr in puffs:
        circle(c, px - pr * 0.25, py - pr * 0.3, pr * 0.45, "#8a7c73", None, a=90)
    if glow:
        gy = ground_y - 40 * s
        c.drawRect(skia.Rect.MakeLTRB(-W, gy - 160 * s, W * 2, ground_y + 40),
                   P(shader=lin_grad(0, gy - 160 * s, 0, ground_y,
                                     [C("#ff7a1a", 0), C("#ff7a1a", int(170 * glow))])))
        c.save()
        c.clipPath(body)
        c.restore()


# ================================================================ şehir
def tiles_roof(c, x, y, w, h, color="#c4552f", overhang=18):
    pts = [(x - overhang, y), (x + w * 0.12, y - h), (x + w * 0.88, y - h), (x + w + overhang, y)]
    poly(c, pts, color)
    for k in range(1, int(w / 26) + 1):
        xx = x + k * 26
        line(c, xx - 6, y - 4, lerp(xx, x + w / 2, 0.1) - 6, y - h + 4, shade(color, -0.25), 3)
    line(c, x - overhang, y, x + w + overhang, y, OUT, 6)


def house(c, x, by, w, h, wall="#f1ddb0", band="#a8342b", roof="#c4552f", door=True, windows=2,
          columns=0, sign=None, sign_color="#a8342b", damaged=0.0, scaffold=False, open_front=False, t=0.0,
          seed=0, roof_h=46):
    rect(c, x, by - h, w, h, wall)
    rect(c, x, by - h * 0.32, w, h * 0.32, band, ow=4)
    line(c, x, by - h * 0.32, x + w, by - h * 0.32, OUT, 4)
    if roof:
        tiles_roof(c, x, by - h, w, roof_h, roof)
    if door:
        dw = min(70, w * 0.28)
        dx = x + w / 2 - dw / 2
        p = skia.Path()
        p.moveTo(dx, by)
        p.lineTo(dx, by - 110)
        p.quadTo(dx + dw / 2, by - 150, dx + dw, by - 110)
        p.lineTo(dx + dw, by)
        p.close()
        draw(c, p, "#5b3a22")
        line(c, dx + dw / 2, by - 4, dx + dw / 2, by - 130, shade("#5b3a22", -0.3), 3)
    for i in range(windows):
        wx = x + (i + 1) * w / (windows + 1) - 16
        if door and abs(wx + 16 - (x + w / 2)) < 50:
            continue
        rect(c, wx, by - h * 0.78, 32, 36, "#3b2a22", r=4)
        line(c, wx + 16, by - h * 0.78, wx + 16, by - h * 0.78 + 36, "#8b6b4a", 3)
    for i in range(columns):
        cx = x + 20 + i * (w - 40) / max(1, columns - 1)
        rect(c, cx - 11, by - h * 0.95, 22, h * 0.95, "#f7efe0", ow=4)
        rect(c, cx - 16, by - h * 0.98, 32, 12, "#e8dcc4", ow=4)
    if sign:
        lines_ = sign.split("\n")
        for i, s in enumerate(lines_):
            text(c, s, x + w / 2, by - h * 0.5 + i * 26 - (len(lines_) - 1) * 13, 22, sign_color, "serif")
    if damaged > 0:
        for k in range(3):
            px = x + w * (0.25 + 0.25 * k)
            pts = [(px, by - h)]
            yy = by - h
            for j in range(5):
                yy += h * 0.12 * damaged
                pts.append((px + (hash01(k * 9 + j, seed) - 0.5) * 30, yy))
            c.drawPath(path_from(pts, False), P(OUT, stroke=4))
    if scaffold:
        for k in range(3):
            xx = x - 20 + k * (w + 40) / 2
            line(c, xx, by, xx, by - h - 40, "#9c6b3c", 8)
        for k in range(3):
            yy = by - 50 - k * (h / 3)
            line(c, x - 30, yy, x + w + 30, yy, "#9c6b3c", 8)
            rect(c, x - 30, yy - 8, w + 60, 8, "#c48a52", ow=3)


def temple(c, x, by, w, h, collapsed=0.0, t=0.0):
    rect(c, x - 20, by - 40, w + 40, 40, "#e8dcc4")
    n = 6
    ch = h - 120
    for i in range(n):
        cx = x + 20 + i * (w - 40) / (n - 1)
        fall = clamp(collapsed * 2 - i * 0.25)
        ang = ease(fall) * (90 if i % 2 else -90)
        if fall < 1:
            with Local(c, cx, by - 40, 1.0, rot=ang):
                rect(c, -16, -ch, 32, ch, "#f7efe0", ow=4)
                for k in range(3):
                    line(c, -8 + k * 8, -ch + 10, -8 + k * 8, -10, "#d8ccb4", 3)
        else:
            d = 1 if i % 2 else -1
            for k in range(3):
                px = cx + d * (20 + k * ch / 3 + k * 14)
                rect(c, min(px, px + d * ch / 3.4), by - 52 + 6 * (k % 2), ch / 3.4, 30, "#f1e6cf", ow=4, r=6)
            for k in range(4):
                circle(c, cx + (hash01(i * 7 + k, 3) - 0.5) * 90, by - 20 - 14 * hash01(i + k, 4),
                       10 + 8 * hash01(i * 3 + k, 5), "#d8ccb4", OUT, 3)
    if collapsed < 0.4:
        poly(c, [(x - 30, by - h + 80), (x + w + 30, by - h + 80), (x + w / 2, by - h - 10)], "#f1e6cf")
        rect(c, x - 30, by - h + 80, w + 60, 26, "#e8dcc4")


def street(c, W, y, h=170, t=0.0, stones=True, curb_col="#b8ad9a", road="#8d867c"):
    rect(c, -100, y, W + 200, 40, curb_col, ow=4)
    rect(c, -100, y + 40, W + 200, h, road, ow=4)
    for k in range(int(W / 70) + 3):
        for r in range(3):
            xx = k * 70 + (r % 2) * 35 - 40
            yy = y + 52 + r * 45
            poly(c, [(xx, yy), (xx + 58, yy + 4), (xx + 54, yy + 38), (xx + 4, yy + 34)],
                 shade(road, 0.08 * hash01(k * 3 + r, 2)), shade(road, -0.3), 2)
    # araba tekerlek izleri
    for yy in (y + 85, y + 165):
        line(c, -100, yy, W + 100, yy, shade(road, -0.35), 6)
    if stones:
        street_stones(c, W * 0.62, y)


def street_stones(c, sx, y):
    for k in range(3):
        ellipse(c, sx, y + 70 + k * 52, 46, 22, "#c9bfae", OUT, 5)
        ellipse(c, sx, y + 66 + k * 52, 36, 14, "#ddd4c4", None)


def graffiti_wall(c, x, y, w, h, t, reveal=1.0):
    rect(c, x, y, w, h, "#efe0bc", r=8)
    for i in range(30):
        circle(c, x + hash01(i, 11) * w, y + hash01(i, 12) * h, 3 + 6 * hash01(i, 13), "#d9c79f", None)
    msgs = [("CN HELVIVM SABINVM AED O V F", "#a8342b", 64, 0.17, -1.5, "SEÇİM İLANI"),
            ("ADMIROR TE PARIES NON CECIDISSE", "#3b2a22", 50, 0.45, 1.0, None),
            ("QVI TOT SCRIPTORVM TAEDIA SVSTINEAS", "#3b2a22", 50, 0.58, 1.0, None),
            ("SECVNDVS HIC FVIT", "#5b3a22", 46, 0.84, -2.5, "“SECUNDUS BURADAYDI”")]
    for i, (s, col, sz, fy, rot, note) in enumerate(msgs):
        k = clamp(reveal * len(msgs) - i)
        if k <= 0:
            continue
        n = int(len(s) * k)
        c.save()
        c.translate(x + w / 2, y + h * fy + 12)
        c.rotate(rot)
        text(c, s[:n], 0, 0, sz, col, "serif", a=235)
        c.restore()
        if note and k >= 1:
            from .chars import tag
            tag(c, x + 230, y + h * fy + 62, note, 30, bg="#2a1a10", rot=-3)


# ================================================================ fırın & yiyecek
def bread(c, x, y, r, burnt=0.0, stamp=True):
    col = mix("#c98a3e", "#2f2724", burnt)
    circle(c, x, y, r, col)
    circle(c, x - r * 0.25, y - r * 0.3, r * 0.45, mix("#e7b26a", "#4a403b", burnt), None, a=150)
    for k in range(8):
        a = k * math.pi / 4
        line(c, x + math.cos(a) * r * 0.25, y + math.sin(a) * r * 0.25, x + math.cos(a) * r * 0.9,
             y + math.sin(a) * r * 0.9, shade(col, -0.35), max(2, r * 0.07))
    if stamp:
        circle(c, x, y, r * 0.22, shade(col, -0.2), shade(col, -0.45), max(2, r * 0.05))


def oven(c, x, by, s=1.0, t=0.0, fire=1.0):
    with Local(c, x, by, s):
        rect(c, -230, -60, 460, 60, "#a0522d")
        p = skia.Path()
        p.moveTo(-200, -60)
        p.cubicTo(-200, -330, 200, -330, 200, -60)
        p.close()
        draw(c, p, "#b5653a")
        c.save()
        c.clipPath(p, doAntiAlias=True)
        for row in range(8):
            for k in range(-6, 7):
                bx = k * 40 + (row % 2) * 20
                rect(c, bx - 18, -80 - row * 30, 36, 24, shade("#b5653a", 0.08 * hash01(k + row * 13, 3) - 0.04),
                     shade("#b5653a", -0.3), 2, r=3)
        c.restore()
        draw(c, p, None, OUT, 6)
        rect(c, -50, -330, 100, 120, "#9a5530")
        q = skia.Path()
        q.moveTo(-90, -60)
        q.lineTo(-90, -130)
        q.quadTo(0, -210, 90, -130)
        q.lineTo(90, -60)
        q.close()
        draw(c, q, "#1a0f0a")
        if fire > 0:
            fl = 0.85 + 0.15 * math.sin(t * 13) * math.sin(t * 7.3)
            circle(c, 0, -90, 120 * fl, None, None,
                   shader=rad_grad(0, -90, 120 * fl, [C("#ffd27a", int(240 * fire)), C("#ff6a1f", int(160 * fire)),
                                                       C("#ff3d00", 0)]))
            for i in range(5):
                fx = -50 + i * 25
                fh = 40 + 25 * math.sin(t * 9 + i * 1.7)
                poly(c, [(fx - 14, -64), (fx + 2 * math.sin(t * 7 + i), -64 - fh), (fx + 14, -64)], "#ffb347",
                     None, a=int(230 * fire))
        smoke_puffs(c, 0, -340, t, 5, 1.0, "#cfc8c2", 160, 170)


def mill(c, x, by, s=1.0, t=0.0, rot=1.0):
    with Local(c, x, by, s):
        rect(c, -90, -40, 180, 40, "#7d756d")
        poly(c, [(-70, -40), (70, -40), (40, -170), (-40, -170)], "#5f5852")
        poly(c, [(-62, -150), (62, -150), (20, -215), (62, -280), (-62, -280), (-20, -215)], "#6e665f")
        ph = t * 1.6 * rot
        for k in range(4):
            xx = 55 * math.sin(ph + k * math.pi / 2)
            if math.cos(ph + k * math.pi / 2) > 0:
                line(c, xx * 0.8, -160, xx * 0.35, -212, shade("#6e665f", -0.25), 4)
                line(c, xx * 0.35, -218, xx * 0.8, -272, shade("#6e665f", -0.25), 4)
        bx = 150 * math.cos(ph)
        line(c, -bx, -215, bx, -215, "#8b5a2b", 16)
        line(c, -bx, -215, bx, -215, "#a8723d", 8)
        for i in range(6):
            f = (t * 0.6 + i / 6) % 1
            circle(c, -66 - f * 20, -45 + f * 30, 4, "#f4efe6", None, a=int(255 * (1 - f)))
        ellipse(c, 0, -282, 60, 14, "#4a443f")


def amphora(c, x, y, s=1.0, color="#c66a3d"):
    with Local(c, x, y, s):
        p = path_from([(-14, -120), (14, -120), (18, -100), (34, -70), (28, -20), (0, 0), (-28, -20), (-34, -70),
                       (-18, -100)], True, True)
        draw(c, p, color)
        line(c, -16, -110, -30, -86, OUT, 5)
        line(c, 16, -110, 30, -86, OUT, 5)
        line(c, -26, -60, 26, -60, shade(color, -0.25), 4)


def thermopolium(c, x, by, w=760, t=0.0, steam=1.0):
    h = 150
    rect(c, x, by - h, w, h, "#b23a2e")
    for i in range(int(w / 70)):
        mx = x + 20 + i * 70
        poly(c, [(mx, by - 30), (mx + 30, by - 70), (mx + 55, by - 40), (mx + 22, by - 18)],
             ["#e8e1d4", "#c9b98f", "#8faa86", "#e3c7a0"][i % 4], OUT, 3)
    text(c, "THERMOPOLIVM", x + w / 2, by - h + 52, 30, "#f7d774", "serif")
    rect(c, x - 10, by - h - 22, w + 20, 24, "#e9e1cf", r=6)
    foods = ["#d98f3a", "#7a3b2a", "#6a8f3a", "#c94f3a", "#e7c46a"]
    for i in range(5):
        dx = x + 70 + i * (w - 140) / 4
        ellipse(c, dx, by - h - 10, 50, 14, "#3a2a22", OUT, 4)
        ellipse(c, dx, by - h - 8, 40, 9, foods[i], None)
        if steam:
            smoke_puffs(c, dx, by - h - 18, t + i, 4, 0.6, "#ffffff", 110, int(150 * steam), seed=i)


def amphora_shelf(c, x, y, n=5, s=0.8):
    rect(c, x - 20, y, n * 70 + 40, 18, "#8b5a2b")
    cols = ["#c66a3d", "#b85c35", "#d47b46"]
    for i in range(n):
        amphora(c, x + 20 + i * 70, y, s, cols[i % 3])


def pomegranate(c, x, y, r=34):
    circle(c, x, y, r, "#c0392b")
    poly(c, [(x - 10, y - r + 4), (x - 14, y - r - 14), (x - 4, y - r - 6), (x, y - r - 16), (x + 4, y - r - 6),
             (x + 14, y - r - 14), (x + 10, y - r + 4)], "#9b2d22", OUT, 4)
    circle(c, x - r * 0.35, y - r * 0.35, r * 0.25, "#e8665a", None)


# ================================================================ deniz & gemi
def sea(c, W, y, H, t, top="#3a9ad0", bottom="#1d5f8f"):
    c.drawRect(skia.Rect.MakeLTRB(-W, y, 2 * W, H + 400), P(shader=lin_grad(0, y, 0, H, [top, bottom])))
    line(c, -W, y, 2 * W, y, OUT, 5)
    for row in range(6):
        yy = y + 30 + row * 50
        for k in range(14):
            xx = (k * 160 + row * 70 + t * (30 + row * 8)) % (W + 300) - 150
            p = skia.Path()
            p.moveTo(xx, yy)
            p.quadTo(xx + 20, yy - 10, xx + 40, yy)
            c.drawPath(p, P("#ffffff", 140, stroke=4))


def ship(c, x, y, s=1.0, t=0.0, flip=False, sail="#c0392b"):
    with Local(c, x, y + 4 * math.sin(t * 1.5), s, flip):
        for k in range(8):
            ox = -130 + k * 34
            a = math.sin(t * 3 + k * 0.2) * 0.4
            line(c, ox, -10, ox + 30 * math.sin(a), 60, "#6b4a2b", 5)
        p = path_from([(-200, -40), (200, -40), (240, -80), (220, -10), (150, 30), (-150, 30), (-230, -30)],
                      True, True)
        draw(c, p, "#8b5a2b")
        line(c, -180, -10, 190, -10, "#c48a52", 6)
        ellipse(c, 175, -18, 10, 8, "#ffffff", ow=3)
        circle(c, 177, -18, 4, "#111111", None)
        line(c, 0, -40, 0, -260, "#5b3a22", 9)
        p2 = path_from([(-110, -240), (110, -240), (100 + 8 * math.sin(t * 2), -80), (-100 + 8 * math.sin(t * 2),
                                                                                     -80)], True, True)
        draw(c, p2, sail)
        line(c, -105, -160, 105, -160, "#f4efe6", 14)
        line(c, -120, -244, 120, -244, "#5b3a22", 8)


# ================================================================ harita
MAP_PTS = {
    "Misenum": (120, 330), "Napoli": (330, 205), "Herculaneum": (468, 282), "Vezüv": (545, 248),
    "Pompeii": (648, 398), "Stabiae": (622, 474),
}


def bay_map(c, x, y, s, t, ash=0.0, show=None, wind=0.0, pulse=None, red_zone=0.0, fleet=0.0):
    show = show or list(MAP_PTS)
    with Local(c, x, y, s):
        rect(c, -40, -40, 1000, 680, "#e7d7a8", r=24, ow=8)
        c.save()
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-40, -40, 1000, 680), 24, 24)
        c.clipRRect(rr, doAntiAlias=True)
        for i in range(60):
            circle(c, hash01(i, 50) * 960, hash01(i, 51) * 640, 6 + 10 * hash01(i, 52), "#c9d69a", None, a=150)
        coast = [(-60, 340), (60, 345), (120, 318), (160, 300), (240, 255), (330, 228), (410, 250), (470, 300),
                 (540, 350), (610, 405), (640, 430), (628, 470), (580, 520), (470, 560), (380, 600), (300, 700),
                 (-60, 700)]
        p = path_from(coast, True, True)
        draw(c, p, "#5aa9d6", OUT, 5)
        for k in range(10):
            xx = 60 + (k * 97 + t * 10) % 520
            yy = 420 + (k * 53) % 200
            line(c, xx, yy, xx + 30, yy, "#ffffff", 3, a=120)
        circle(c, 300, 660, 40, "#e7d7a8")  # Capri ucu
        # Vezüv
        vx, vy = MAP_PTS["Vezüv"]
        poly(c, [(vx - 60, vy + 40), (vx - 12, vy - 40), (vx + 12, vy - 40), (vx + 60, vy + 40)], "#8c7a62", OUT, 5)
        if red_zone > 0:
            circle(c, vx, vy, 150 * red_zone, "#e74c3c", "#c0392b", 5, a=90)
        if ash > 0:
            fan = skia.Path()
            fan.moveTo(vx, vy - 30)
            a1, a2 = math.radians(5), math.radians(75)
            R = 900 * ash
            fan.lineTo(vx + R * math.cos(a1), vy + R * math.sin(a1))
            fan.lineTo(vx + R * math.cos(a2), vy + R * math.sin(a2))
            fan.close()
            c.drawPath(fan, P(shader=rad_grad(vx, vy, max(R, 1), [C("#3b3431", 220), C("#6b625b", 120)])))
        if wind > 0:
            k = back_out(wind)
            with Local(c, 760, 150, k, rot=33):
                poly(c, [(-110, -22), (40, -22), (40, -52), (120, 0), (40, 52), (40, 22), (-110, 22)], "#ffffff",
                     OUT, 6)
            text(c, "RÜZGÂR", 740, 95, 40, "#ffffff", "title", outline=OUT, ow=8)
        if fleet > 0:
            sx = lerp(MAP_PTS["Misenum"][0], 580, fleet)
            sy = lerp(MAP_PTS["Misenum"][1] + 30, 500, fleet)
            for k in range(3):
                ship(c, sx - k * 50, sy + k * 22, 0.14, t + k, sail="#c0392b")
        for name in show:
            px, py = MAP_PTS[name]
            if name == "Vezüv":
                text(c, tr_upper(name), px, py - 56, 34, "#ffffff", "title", outline=OUT, ow=8)
                continue
            r = 13
            if pulse == name:
                r += 6 * (1 + math.sin(t * 6))
                circle(c, px, py, 30 + 12 * math.sin(t * 6), "#e74c3c", None, a=90)
            circle(c, px, py, r, "#c0392b", OUT, 5)
            ty = py - 26 if name not in ("Stabiae", "Pompeii") else py + 52
            if name == "Pompeii":
                ty = py - 24
                tx = px + 110
            else:
                tx = px
            text(c, tr_upper(name), tx, ty, 32, "#ffffff", "title", outline=OUT, ow=8)
        c.restore()
        rect(c, -40, -40, 1000, 680, None, OUT, 8, r=24)


# ================================================================ saat, kartlar, şeritler
ROMAN = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]


def clock(c, x, y, r, hours, label=None, t=0.0):
    circle(c, x, y, r + 16, "#c9a24a", OUT, 8)
    circle(c, x, y, r, "#f7efdc", OUT, 6)
    for i in range(12):
        a = i * math.pi / 6 - math.pi / 2
        text(c, ROMAN[i], x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78 + r * 0.06, r * 0.15, OUT, "serif")
    ha = (hours % 12) / 12 * 2 * math.pi - math.pi / 2
    ma = (hours % 1) * 2 * math.pi - math.pi / 2
    line(c, x, y, x + math.cos(ma) * r * 0.75, y + math.sin(ma) * r * 0.75, OUT, r * 0.05)
    line(c, x, y, x + math.cos(ha) * r * 0.5, y + math.sin(ha) * r * 0.5, "#a8342b", r * 0.08)
    circle(c, x, y, r * 0.07, OUT, None)
    if label:
        rect(c, x - r * 0.75, y + r + 34, r * 1.5, r * 0.42, "#2a1a10", "#f7efdc", 5, r=18)
        text(c, label, x, y + r + 34 + r * 0.33, r * 0.32, "#ffd24a", "title")


def ribbon(c, x, y, s, size=56, color="#c0392b", fg="#ffffff", rot=-2.5, scale=1.0, a=255):
    w = text_width(s, "title", size) + size * 1.3
    h = size * 1.45
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(scale, scale)
    dark = shade(color, -0.35)
    for side in (-1, 1):
        ex = side * (w / 2 + size * 0.2)
        poly(c, [(side * w / 2.4, -h / 2 + h * 0.22), (ex + side * size * 0.9, -h / 2 + h * 0.22),
                 (ex + side * size * 0.45, h * 0.22 + h * 0.12), (ex + side * size * 0.9, h / 2 + h * 0.22),
                 (side * w / 2.4, h / 2 + h * 0.22)], dark, OUT, 5, a=a)
    rect(c, -w / 2, -h / 2, w, h, color, OUT, 6, a=a)
    line(c, -w / 2 + 10, -h / 2 + 10, w / 2 - 10, -h / 2 + 10, shade(color, 0.25), 4, a=a)
    text(c, s, 0, size * 0.38, size, fg, "title", outline=OUT, ow=size * 0.12, a=a)
    c.restore()


def gold_title(c, s, x, y, size, a=255, rot=0):
    c.save()
    c.translate(x, y)
    if rot:
        c.rotate(rot)
    sh = lin_grad(0, -size * 0.8, 0, size * 0.1, ["#fff3a6", "#ffd24a", "#e89a1c"])
    text(c, s, 0, 0, size, "#ffd24a", "title", outline="#2a1a10", ow=size * 0.13, depth=size * 0.09,
         depth_color="#8a4b12", shader=sh, a=a)
    c.restore()


def stat_card(c, x, y, big, caption, k=1.0, color="#ffd24a", size=120):
    """k: 0..1 giriş animasyonu"""
    if k <= 0:
        return
    from . import core as _core
    _core.event(("stat", big, caption), k)
    sc = back_out(k)
    c.save()
    c.translate(x, y)
    c.scale(sc, sc)
    w = max(text_width(big, "title", size), text_width(caption, "black", size * 0.3)) + size * 0.9
    h = size * 1.75
    rect(c, -w / 2 + 10, -h / 2 + 12, w, h, "#000000", None, a=70, r=28)
    rect(c, -w / 2, -h / 2, w, h, "#2a1a10", "#f7efdc", 6, r=28)
    gold_title(c, big, 0, size * 0.22, size)
    text(c, caption, 0, h / 2 - size * 0.22, size * 0.3, "#f7efdc", "black")
    c.restore()


def badge(c, x, y, s, size=34, a=255):
    w = text_width(s, "title", size) + size * 1.6
    h = size * 1.5
    rect(c, x, y, w, h, "#2a1a10", "#ffd24a", 4, a=a, r=h / 2)
    circle(c, x + h / 2, y + h / 2, size * 0.32, "#ffd24a", None, a=a)
    text(c, s, x + h * 0.9, y + h / 2 + size * 0.36, size, "#ffd24a", "title", align="left", a=a)


def hourglass(c, x, y, s=1.0, t=0.0, crack=0.0):
    with Local(c, x, y, s):
        rect(c, -80, -150, 160, 22, "#8b5a2b", r=6)
        rect(c, -80, 128, 160, 22, "#8b5a2b", r=6)
        for sx in (-1, 1):
            line(c, sx * 66, -128, sx * 66, 128, "#a8723d", 10)
        g = path_from([(-56, -128), (56, -128), (8, 0), (56, 128), (-56, 128), (-8, 0)], True, True)
        draw(c, g, "#dff3ff", OUT, 5, a=200)
        f = (t * 0.15) % 1.0
        poly(c, [(-40 * (1 - f), -100 + 90 * f), (40 * (1 - f), -100 + 90 * f), (4, -4), (-4, -4)], "#e8b65a", None)
        poly(c, [(-50, 124), (50, 124), (30 * f + 6, 124 - 70 * f), (-30 * f - 6, 124 - 70 * f)], "#e8b65a", None)
        line(c, 0, -6, 0, 120, "#e8b65a", 3)
        if crack > 0:
            pts = [(-50, -110), (-10, -60), (-30, -20), (10, 20), (-6, 60), (30, 110)]
            n = max(2, int(len(pts) * crack))
            c.drawPath(path_from(pts[:n], False), P("#ffffff", stroke=6))
            c.drawPath(path_from(pts[:n], False), P(OUT, stroke=2))


def plaster_figure(c, x, y, s=1.0, variant=0):
    col, dark = "#d9d4cc", "#a9a39a"
    with Local(c, x, y, s, flip=variant % 2 == 1):
        if variant in (0, 1):
            ellipse(c, 0, -60, 120, 55, col, dark, 6)
            circle(c, 110, -90, 42, col, dark, 6)
            poly(c, [(60, -110), (120, -150), (150, -130), (90, -90)], col, dark, 6, smooth=True)
            poly(c, [(-110, -40), (-170, -10), (-160, 10), (-100, -10)], col, dark, 6, smooth=True)
        else:
            ellipse(c, 0, -80, 70, 80, col, dark, 6)
            circle(c, 40, -160, 40, col, dark, 6)
            poly(c, [(20, -120), (90, -190), (100, -170), (40, -100)], col, dark, 6, smooth=True)
        for i in range(8):
            circle(c, -80 + hash01(i, variant + 60) * 160, -120 + hash01(i, variant + 61) * 100, 4, dark, None)


def modern_city(c, W, by, t=0.0, x0=0, x1=None, seed=4):
    x1 = W if x1 is None else x1
    x = x0
    i = 0
    cols = ["#f1c27d", "#e8a87c", "#f7d6a8", "#d5a6bd", "#a3c4bc", "#f2e8cf", "#e07a5f"]
    while x < x1:
        w = 60 + 70 * hash01(i, seed)
        h = 70 + 160 * hash01(i, seed + 1)
        col = cols[int(hash01(i, seed + 2) * len(cols))]
        rect(c, x, by - h, w, h, col, OUT, 4)
        for r in range(int(h / 34)):
            for k in range(int(w / 26)):
                rect(c, x + 8 + k * 26, by - h + 12 + r * 34, 12, 16, "#5b6b7b", None)
        x += w + 4
        i += 1


def boathouse(c, x, by, n=5, w=170, h=200):
    rect(c, x - 30, by - h - 80, n * w + 60, h + 80, "#b49a72")
    for i in range(n):
        ax = x + i * w + 15
        p = skia.Path()
        p.moveTo(ax, by)
        p.lineTo(ax, by - h + 60)
        p.quadTo(ax + (w - 30) / 2, by - h - 30, ax + w - 30, by - h + 60)
        p.lineTo(ax + w - 30, by)
        p.close()
        draw(c, p, "#2a201b")


def slope_flow(c, x0, y0, x1, y1, k, t, s=1.0, seed=0):
    """Dağ yamacından aşağı akan kızgın kül bulutu (düzensiz, yere yapışık)."""
    if k <= 0:
        return
    pts = []
    n = 34
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L  # yamaca dik
    if ny > 0:
        nx, ny = -nx, -ny  # yukarı doğru
    for i in range(n):
        d = (i / (n - 1)) * k
        for row in range(3):
            if row == 2 and d < 0.3:
                continue
            base_r = (45 + 150 * d) * s
            r = base_r * (0.55 + 0.45 * hash01(i * 3 + row, seed)) * (1 + 0.07 * math.sin(t * 2.2 + i + row))
            off = (row * 0.55) * base_r
            jx = (hash01(i * 5 + row, seed + 1) - 0.5) * 50 * s
            px = x0 + (x1 - x0) * d + nx * off + jx
            py = y0 + (y1 - y0) * d + ny * off
            pts.append((px, py, r, d, row))
    for px, py, r, d, row in pts:
        circle(c, px, py, r + 6 * s, OUT, None)
    for px, py, r, d, row in sorted(pts, key=lambda q: -q[4]):
        col = mix("#b0602c", "#7d7069", clamp(d * 1.2 + row * 0.25))
        circle(c, px, py, r, col, None)
    for px, py, r, d, row in pts:
        if row > 0:
            circle(c, px - r * 0.25, py - r * 0.3, r * 0.42, "#b9aea6", None, a=120)
    fx, fy = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    fr = (45 + 150 * k) * s
    circle(c, fx, fy, fr * 1.5, None, None, shader=rad_grad(fx, fy, fr * 1.5, [C("#ff8a2a", 160), C("#ff8a2a", 0)]))
