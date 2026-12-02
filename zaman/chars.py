# -*- coding: utf-8 -*-
"""Çizgi film karakterleri: insan (poz + ifade), eşek."""
import math

import skia

from .core import (OUT, C, P, Local, circle, ellipse, limb, path_from, draw, poly, line, rect,
                   shade, text, hash01, text_width)

SKINS = ["#f2c49b", "#e0a878", "#c98d5e", "#a8724a", "#f5d0ae"]
TUNICS = ["#c0392b", "#d9a441", "#4f7cac", "#6a994e", "#9b5de5", "#e07a5f", "#3d405b", "#81b29a",
          "#f2cc8f", "#b56576"]
HAIRS = ["#3b2416", "#1f1410", "#6b4423", "#a0522d", "#2c2c2c"]


def _arm_pts(sx, sy, th, bend, l1=62, l2=56):
    ex = sx + l1 * math.sin(th)
    ey = sy + l1 * math.cos(th)
    hx = ex + l2 * math.sin(th + bend)
    hy = ey + l2 * math.cos(th + bend)
    return [(sx, sy), (ex, ey), (hx, hy)]


def pose_angles(pose, t, ph):
    """-> (L(th,bend), R(th,bend), legL, legR, bob, lean)"""
    s = math.sin(ph)
    breath = 0.04 * math.sin(t * 2.1)
    L, R = (-0.22 - breath, -0.18), (0.22 + breath, 0.18)
    legL = legR = 0.0
    bob, lean = 0.0, 0.0
    if pose == "walk":
        L = (-0.12 + 0.45 * s, -0.25)
        R = (0.12 - 0.45 * s, 0.25)
        legL, legR = 0.38 * s, -0.38 * s
        bob = -abs(math.cos(ph)) * 7
    elif pose == "run":
        L = (0.1 + 0.9 * s, 1.5)
        R = (0.1 - 0.9 * s, 1.5)
        legL, legR = 0.75 * s, -0.75 * s
        bob = -abs(math.cos(ph)) * 14
        lean = 0.12
    elif pose == "arms_up":
        w = 0.2 * math.sin(t * 14)
        L, R = (-2.55 + w, 0.35), (2.55 + w, -0.35)
    elif pose == "panic_run":
        w = 0.3 * math.sin(t * 14)
        L, R = (-2.4 + w, 0.3), (2.4 - w, -0.3)
        legL, legR = 0.75 * s, -0.75 * s
        bob = -abs(math.cos(ph)) * 14
        lean = 0.08
    elif pose == "point":
        R = (1.55, -0.05)
    elif pose == "knead":
        k = 0.22 * math.sin(t * 7)
        L, R = (0.75 + k, 0.75), (0.95 + k, 0.65)
    elif pose == "hold":
        L, R = (0.25, 1.35), (0.3, 1.3)
    elif pose == "shrug":
        L, R = (-1.0, -1.5), (1.0, 1.5)
    elif pose == "write":
        L = (0.35, 1.25)
        R = (0.45, 1.45 + 0.12 * math.sin(t * 11))
    elif pose == "think":
        L, R = (0.25, 1.45), (0.35, 2.55)
    elif pose == "wave":
        L = (-0.22, -0.18)
        R = (2.5 + 0.35 * math.sin(t * 9), 0.35)
    elif pose == "shovel":
        k = 0.35 * math.sin(t * 3.2)
        L, R = (0.9 + k, 0.4), (1.2 + k, 0.2)
    elif pose == "push":
        k = 0.06 * math.sin(t * 3)
        L, R = (1.35 + k, 0.15), (1.45 + k, 0.1)
        legL, legR = 0.35 * s, -0.35 * s
        bob = -abs(math.cos(ph)) * 5
        lean = 0.18
    elif pose == "cower":
        L, R = (1.9, 1.2), (-1.9 + 0.1, -1.2)
        bob = 10
    elif pose == "hands_hips":
        L, R = (-0.6, 2.0), (0.6, -2.0)
    return L, R, legL, legR, bob, lean


def person(c, x, y, s=1.0, flip=False, skin="#f2c49b", tunic="#c0392b", trim=None, hair="#3b2416",
           hair_style="short", beard=None, hat=None, apron=False, cloak=None, toga=False, expr="neutral",
           pose="idle", t=0.0, phase=None, look=(0.3, 0.0), label=None, old=False, speed=8.0, blink_seed=0,
           mouth_open=None, sweat=False, alpha=255, sooty=0.0):
    ph = t * speed if phase is None else phase
    L, R, legL, legR, bob, lean = pose_angles(pose, t, ph)
    if old and hair_style != "bald":
        hair = "#c9c4bb"
    with Local(c, x, y, s, flip):
        c.save()
        c.translate(0, bob)
        if lean:
            c.rotate(math.degrees(lean))
        # pelerin
        if cloak:
            poly(c, [(-50, -215), (50, -215), (78, -70), (0, -60), (-78, -70)], cloak, smooth=False)
        # bacaklar
        for hx, a in ((-20, legL), (20, legR)):
            fx = hx + 100 * math.sin(a)
            fy = -105 + 100 * math.cos(a)
            limb(c, [(hx, -110), (fx, fy)], skin, 22, 5)
            ellipse(c, fx + 9, fy + 2, 20, 9, "#5a3a22", ow=4)
            line(c, fx - 6, fy - 14, fx + 10, fy - 6, "#5a3a22", 4)
        # tunik
        tp = path_from([(-44, -222), (44, -222), (62, -92), (30, -86), (0, -90), (-30, -86), (-62, -92)],
                       True, False)
        draw(c, tp, tunic)
        if trim:
            line(c, -60, -100, 60, -100, trim, 9, cap="butt")
        # kemer
        line(c, -50, -150, 50, -150, shade(tunic, -0.35), 8, cap="butt")
        if apron:
            poly(c, [(-38, -150), (38, -150), (46, -96), (-46, -96)], "#f4efe6", ow=4)
            for i in range(5):
                circle(c, -30 + hash01(i, 3) * 60, -140 + hash01(i, 5) * 40, 3, "#ffffff", None)
        if toga:
            poly(c, [(-44, -222), (-20, -222), (52, -130), (40, -112)], "#f4efe6", ow=4)
        if sooty:
            for i in range(14):
                circle(c, -50 + hash01(i, 21) * 100, -215 + hash01(i, 22) * 120, 5 + 5 * hash01(i, 23),
                       "#6f6a66", None, a=int(160 * sooty))
        # kollar
        for side, (th, bend) in ((-1, L), (1, R)):
            pts = _arm_pts(side * 40, -205, th, bend)
            limb(c, pts, tunic if side else skin, 22, 5)
            # kol: omuzdan dirseğe tunik kolu, dirsekten ele ten
            limb(c, [pts[1], pts[2]], skin, 20, 0)
            limb(c, [pts[0], ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)], tunic, 22, 0)
            circle(c, pts[2][0], pts[2][1], 13, skin, ow=4)
        c.restore()
        # kafa
        c.save()
        c.translate(0, bob)
        if lean:
            c.rotate(math.degrees(lean))
        hy = -288
        circle(c, -62, hy + 6, 13, skin, ow=4)
        circle(c, 62, hy + 6, 13, skin, ow=4)
        if hair_style == "long":
            poly(c, [(-70, hy - 20), (70, hy - 20), (74, hy + 70), (-74, hy + 70)], hair, smooth=True)
        circle(c, 0, hy, 64, skin)
        if sooty:
            for i in range(8):
                circle(c, -40 + hash01(i, 31) * 80, hy - 30 + hash01(i, 32) * 70, 4 + 4 * hash01(i, 33),
                       "#6f6a66", None, a=int(150 * sooty))
        if beard:
            bp = path_from([(-62, hy + 2), (-50, hy + 52), (0, hy + 76), (50, hy + 52), (62, hy + 2),
                            (40, hy + 26), (0, hy + 34), (-40, hy + 26)], True, True)
            draw(c, bp, hair if beard != "white" else "#e8e4dc")
        # saç
        if hair_style in ("short", "curly", "long"):
            hp = skia.Path()
            hp.moveTo(-66, hy - 2)
            hp.cubicTo(-74, hy - 92, 74, hy - 92, 66, hy - 2)
            for i, fx in enumerate(range(52, -67, -14)):
                hp.lineTo(fx, hy - 30 + (10 if i % 2 else 0))
            hp.close()
            draw(c, hp, hair)
            if hair_style == "curly":
                for i in range(7):
                    circle(c, -54 + i * 18, hy - 52 - 6 * math.sin(i), 13, hair, ow=4)
        elif hair_style == "bald" and old:
            for sx in (-1, 1):
                hp = path_from([(sx * 66, hy - 5), (sx * 60, hy - 40), (sx * 44, hy - 30), (sx * 52, hy)], True)
                draw(c, hp, "#d8d3ca")
        # şapka
        if hat == "baker":
            hp = path_from([(-60, hy - 36), (-66, hy - 82), (-30, hy - 112), (30, hy - 112), (66, hy - 82),
                            (60, hy - 36)], True, True)
            draw(c, hp, "#f7f3ea")
            rect(c, -62, hy - 46, 124, 16, "#e3d9c6", r=6, ow=4)
        elif hat == "helmet":
            hp = skia.Path()
            hp.moveTo(-70, hy - 8)
            hp.cubicTo(-76, hy - 100, 76, hy - 100, 70, hy - 8)
            hp.close()
            draw(c, hp, "#c9b27a")
            poly(c, [(-70, hy - 10), (-56, hy + 34), (-44, hy - 6)], "#c9b27a", ow=4)
            poly(c, [(70, hy - 10), (56, hy + 34), (44, hy - 6)], "#c9b27a", ow=4)
            cp = skia.Path()
            cp.moveTo(-48, hy - 70)
            cp.cubicTo(-40, hy - 140, 40, hy - 140, 48, hy - 70)
            cp.lineTo(30, hy - 72)
            cp.cubicTo(24, hy - 112, -24, hy - 112, -30, hy - 72)
            cp.close()
            draw(c, cp, "#c0392b")
        elif hat == "tricorn":
            poly(c, [(-92, hy - 40), (0, hy - 64), (92, hy - 40), (60, hy - 104), (0, hy - 88), (-60, hy - 104)],
                 "#2b2b33", smooth=False)
        elif hat == "tophat":
            rect(c, -80, hy - 58, 160, 16, "#26262c", r=6)
            rect(c, -48, hy - 150, 96, 96, "#26262c", r=6)
            rect(c, -48, hy - 76, 96, 14, "#8b2d2d", ow=0)
        elif hat == "wreath":
            for i in range(9):
                a = math.pi * (1.05 + i * 0.11)
                ellipse(c, 60 * math.cos(a), hy - 10 + 58 * math.sin(a), 12, 7, "#5f8f3a", ow=3)
        elif hat == "cap":
            hp = skia.Path()
            hp.moveTo(-66, hy - 20)
            hp.cubicTo(-70, hy - 96, 70, hy - 96, 66, hy - 20)
            hp.close()
            draw(c, hp, "#e9e1cf")
        # yüz
        blink = (math.fmod(t + hash01(blink_seed) * 3, 3.7) < 0.12)
        wide = expr in ("scared", "shock")
        ex_ry = 3 if blink else (29 if wide else 24)
        for sx in (-1, 1):
            ellipse(c, sx * 23, hy - 6, 21 if not wide else 24, ex_ry, "#ffffff", ow=4)
            if not blink:
                pr = 7 if wide else 9
                circle(c, sx * 23 + look[0] * 9, hy - 4 + look[1] * 10, pr, "#111111", None)
                circle(c, sx * 23 + look[0] * 9 - 2.5, hy - 7 + look[1] * 10, 2.5, "#ffffff", None)
        # kaşlar
        bc = "#2a1a10" if hair_style != "bald" else "#6b5b4b"
        if old:
            bc = "#9a948a"
        for sx in (-1, 1):
            if expr in ("worried", "sad", "scared"):
                line(c, sx * 10, hy - 42, sx * 36, hy - 36, bc, 6)
            elif expr in ("angry", "determined"):
                line(c, sx * 10, hy - 34, sx * 38, hy - 44, bc, 6)
            elif expr == "shock":
                line(c, sx * 12, hy - 50, sx * 36, hy - 52, bc, 6)
            else:
                line(c, sx * 12, hy - 40, sx * 36, hy - 42, bc, 6)
        if old:
            for sx in (-1, 1):
                line(c, sx * 46, hy - 2, sx * 54, hy + 4, OUT, 3)
        # ağız
        my = hy + 36
        mo = mouth_open
        if mo is not None and mo > 0.05:
            ellipse(c, 0, my, 12 + 4 * mo, 4 + 12 * mo, "#5a1a14", ow=4)
        elif expr in ("happy", "proud"):
            mp = skia.Path()
            mp.moveTo(-20, my - 6)
            mp.quadTo(0, my + 18, 20, my - 6)
            mp.close()
            draw(c, mp, "#5a1a14", ow=4)
        elif expr in ("scared", "shock"):
            ellipse(c, 0, my + 2, 13, 17, "#5a1a14", ow=4)
            ellipse(c, 0, my + 11, 8, 5, "#d4544a", None)
        elif expr == "worried":
            line(c, -15, my + 2, 15, my - 2, OUT, 5)
        elif expr == "sad":
            mp = skia.Path()
            mp.moveTo(-16, my + 6)
            mp.quadTo(0, my - 8, 16, my + 6)
            c.drawPath(mp, P(OUT, stroke=5))
        elif expr == "determined":
            line(c, -14, my, 14, my, OUT, 5)
        else:
            mp = skia.Path()
            mp.moveTo(-14, my)
            mp.quadTo(0, my + 7, 14, my)
            c.drawPath(mp, P(OUT, stroke=5))
        if sweat:
            dp = path_from([(66, hy - 40), (74, hy - 22), (66, hy - 16), (58, hy - 22)], True, True)
            draw(c, dp, "#9fd8ff", ow=3)
        c.restore()
    if label:
        top = {"tophat": 470, "baker": 430, "helmet": 445}.get(hat, 400)
        tag(c, x, y - top * s - 6 * math.sin(t * 3), label, max(26, 34 * s))


def tag(c, x, y, s, size=34, bg="#2a1a10", fg="#ffffff", rot=-3):
    w = text_width(s, "title", size) + size * 0.9
    h = size * 1.35
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    rect(c, -w / 2, -h / 2, w, h, bg, "#f7f3ea", max(2, size * 0.08), r=h * 0.25)
    text(c, s, 0, size * 0.36, size, fg)
    c.restore()


def crowd_person(c, x, y, s, idx, t, pose="walk", expr="neutral", flip=None, **kw):
    sk = SKINS[int(hash01(idx, 1) * len(SKINS))]
    tu = TUNICS[int(hash01(idx, 2) * len(TUNICS))]
    hr = HAIRS[int(hash01(idx, 3) * len(HAIRS))]
    hs = ["short", "curly", "long", "short", "bald"][int(hash01(idx, 4) * 5)]
    bd = "short" if hash01(idx, 5) > 0.7 and hs != "long" else None
    if flip is None:
        flip = hash01(idx, 6) > 0.5
    d = dict(flip=flip, skin=sk, tunic=tu, hair=hr, hair_style=hs, beard=bd, pose=pose,
             t=t + hash01(idx, 7) * 5, expr=expr, blink_seed=idx, speed=7 + hash01(idx, 8) * 3)
    d.update(kw)
    person(c, x, y, s, **d)


def donkey(c, x, y, s=1.0, flip=False, t=0.0, walking=True, phase=None, label=None):
    ph = t * 6 if phase is None else phase
    sw = 0.3 * math.sin(ph) if walking else 0.0
    body = "#8d7b6c"
    with Local(c, x, y, s, flip):
        bob = -abs(math.cos(ph)) * 4 if walking else 0
        c.save()
        c.translate(0, bob)
        # kuyruk
        tp = path_from([(-82, -110), (-104, -70 + 6 * math.sin(t * 3)), (-108, -50)], False)
        c.drawPath(tp, P(OUT, stroke=7))
        ellipse(c, -108, -46, 8, 14, "#4a3c32", ow=3)
        # bacaklar
        for i, (lx, a) in enumerate(((-55, sw), (-35, -sw), (45, -sw), (65, sw))):
            fx = lx + 70 * math.sin(a)
            limb(c, [(lx, -80), (fx, -8)], shade(body, -0.1 if i % 2 else 0), 18, 4)
            rect(c, fx - 11, -14, 22, 14, "#3a2f28", r=4, ow=3)
        ellipse(c, 0, -110, 92, 46, body)
        ellipse(c, 0, -92, 60, 22, "#bfb2a4", None)
        # boyun + kafa
        poly(c, [(50, -140), (88, -190), (118, -175), (80, -110)], body, ow=5)
        for ex in (82, 102):
            ellipse(c, ex, -232, 9, 30, body, ow=4)
            ellipse(c, ex, -228, 4, 20, "#d9b8a8", None)
        c.save()
        c.translate(112, -180)
        c.rotate(25)
        ellipse(c, 0, 0, 46, 28, body)
        ellipse(c, 30, 4, 22, 20, "#cfc3b6", ow=4)
        circle(c, 36, 2, 3, OUT, None)
        c.restore()
        # yele
        for i in range(5):
            circle(c, 56 + i * 9, -150 - i * 11, 7, "#4a3c32", None)
        ellipse(c, 108, -196, 11, 13, "#ffffff", ow=3)
        circle(c, 111, -195, 5, "#111111", None)
        c.restore()
    if label:
        tag(c, x, y - 290 * s, label, 30 * s)


def polyline(c, pts, color, w):
    c.drawPath(path_from(pts, False), P(color, stroke=w))
