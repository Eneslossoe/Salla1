# -*- coding: utf-8 -*-
"""Uzun video sahneleri (1920x1080). Her fonksiyon: f(c, W, H, x) ; x = sahne bağlamı (Ctx)."""
import math

import skia

from . import core
from .core import (OUT, C, P, Cam, Local, circle, ellipse, rect, poly, line, draw, path_from, text, tr_upper,
                   lin_grad, rad_grad, hash01, fbm, mix, shade, clamp, lerp, ease, ease_out, back_out, prog,
                   text_width, wrap, alpha_layer)
from .chars import person, crowd_person, donkey, tag
from . import props as pr

BAKER = dict(skin="#f2c49b", tunic="#d98e3a", hair="#4a2c17", hat="baker", apron=True)
GROUND = 800


def baker(c, x, y, s, t, label=True, **kw):
    d = dict(BAKER)
    d.update(kw)
    person(c, x, y, s, t=t, label="SEN" if label else None, **d)


def day_sky(c, W, H, dark=0.0, orange=0.0):
    top = mix(mix("#5fb8ec", "#c8743a", orange), "#141112", dark)
    bot = mix(mix("#d6f0ff", "#f0b36a", orange), "#3a2d28", dark)
    pr.sky(c, W, H, top, bot)


VBASE, VH, VW = 700, 560, 1500


def vent_y():
    return VBASE - VH * 0.99


def town(c, W, H, x, t, dark=0.0, orange=0.0, grow=0.0, collapse=0.0, pumice=0.0, ash=0.0, smoke=0.0,
         crowd=6, crowd_pose="walk", crowd_expr="neutral", damaged=0.0, scaffold=False, sunv=1.0, vglow=0.0,
         shake=(0, 0), houses_seed=0, show_street=True, birds=0, vx=1250, cloud_a=235, people_y=None,
         ash_col="#a49d96", torches=0.0, col_h=820):
    day_sky(c, W, H, dark, orange)
    if sunv > 0 and dark < 0.5:
        pr.sun(c, 330, 190, 70, t)
    if cloud_a and dark < 0.6:
        pr.clouds(c, W, t, 120, 5, 14, "#ffffff", int(cloud_a * (1 - dark)))
    if birds:
        pr.birds(c, W, t, birds, 240)
    pr.hills(c, W, 690, mix("#a9c97a", "#3c3634", dark), 50, 3, x0=-2200, x1=W + 2200)
    pr.vesuvius(c, vx, VBASE, VW, VH, t, burnt=clamp(grow * 0.6 + ash * 0.5), glow=vglow, smoke=smoke,
                ash=ash * 0.8)
    if grow > 0:
        pr.eruption(c, vx + 12, vent_y(), col_h, t, grow, 1.0, collapse, glow=clamp(grow * 2), dark=dark)
    pr.hills(c, W, 745, mix("#8fb85f", "#3f3a37", dark), 30, 7, x0=-2200, x1=W + 2200)
    # ev sırası (geniş dünya: zoom-out için)
    cols = ["#f1ddb0", "#e9c48f", "#f3e3c3", "#e6b98a", "#f1ddb0", "#ecd1a2"]
    bands = ["#a8342b", "#3d6b8a", "#a8342b", "#6a994e", "#8b3a2e", "#a8342b"]
    for i in range(-5, 12):
        hx = -40 + i * 330
        j = i % 6
        hw = 290 + 30 * hash01(i, houses_seed)
        hh = 190 + 100 * hash01(i, houses_seed + 1)
        pr.house(c, hx, GROUND, hw, hh, mix(cols[j], "#4a403b", dark * 0.7), mix(bands[j], "#2a2220", dark * 0.6),
                 mix("#c4552f", "#4a3a33", dark * 0.7), windows=2, columns=4 if j == 3 else 0,
                 damaged=damaged * (0.6 + 0.4 * hash01(i, 9)), scaffold=scaffold and j in (1, 4), seed=i + 5)
        if torches > 0 and i % 2 == 0:
            tx, ty = hx + hw * 0.2, GROUND - 130
            circle(c, tx, ty, 90, None, None, shader=rad_grad(tx, ty, 90, [C("#ffb347", int(170 * torches)),
                                                                         C("#ff8a1f", 0)]))
            line(c, tx, ty, tx, ty + 50, "#5b3a22", 8)
            poly(c, [(tx - 10, ty), (tx, ty - 30 - 6 * math.sin(t * 12 + i)), (tx + 10, ty)], "#ffcf5a", None)
    if show_street:
        with Local(c, -2000, 0):
            pr.street(c, W + 4000, GROUND, 400, t, stones=False)
        pr.street_stones(c, 1190, GROUND)
    if ash > 0:
        with Local(c, -2000, 0):
            pr.ash_ground(c, W + 4000, GROUND + 40, ash * 220, ash_col)
    # kalabalık
    py = GROUND + 120 if people_y is None else people_y
    for i in range(crowd):
        sp = 70 + 50 * hash01(i, 31)
        d = 1 if hash01(i, 32) > 0.5 else -1
        if crowd_pose in ("walk", "run", "panic_run"):
            xx = (hash01(i, 33) * (W + 400) + d * t * sp * (2.2 if crowd_pose != "walk" else 1)) % (W + 400) - 200
        else:
            xx = 120 + i * (W - 240) / max(1, crowd - 1)
        crowd_person(c, xx, py + 40 * hash01(i, 34), 0.62, i + 10, t, pose=crowd_pose, expr=crowd_expr,
                     flip=(d < 0), sooty=ash * 0.6)
    if pumice > 0:
        pr.pumice(c, W, H, t, pumice)
    if dark > 0:
        c.drawRect(skia.Rect.MakeLTRB(-3000, -3000, W + 3000, H + 3000), P("#0d0807", int(110 * dark)))


def card_in(x, i, d=0.45, delay=0.0):
    return x.k(i, d, delay)


def shake_amt(t, amp):
    return (amp * (fbm(t * 9, 1) - 0.5) * 2, amp * (fbm(t * 9, 2) - 0.5) * 2)


def qmarks(c, x, y, t, n=3, s=1.0):
    for i in range(n):
        yy = y - 30 * i - 10 * math.sin(t * 3 + i)
        text(c, "?", x + 50 * i - 50, yy, 70 * s, "#ffd24a", "title", outline=OUT, ow=10)


def speech(c, x, y, w, lines_, size=40, tail=(0, 60), k=1.0, bg="#fffdf6"):
    if k <= 0:
        return
    core.event(("speech", lines_[0]), k)
    s = back_out(k)
    h = len(lines_) * size * 1.25 + size
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    p = skia.Path()
    p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h, w, h), 30, 30))
    draw(c, p, bg, OUT, 6)
    poly(c, [(-30, -4), (30, -4), (tail[0], tail[1])], bg, None)
    line(c, -30, -1, tail[0], tail[1], OUT, 6)
    line(c, 30, -1, tail[0], tail[1], OUT, 6)
    for i, s_ in enumerate(lines_):
        text(c, s_, 0, -h + size * 1.2 + i * size * 1.25, size, OUT, "black")
    c.restore()


def pop_title(c, s, x, y, size, k, ribbon=False, color="#c0392b"):
    if k <= 0:
        return
    core.event(("title", s), k)
    sc = back_out(k)
    c.save()
    c.translate(x, y)
    c.scale(sc, sc)
    if ribbon:
        pr.ribbon(c, 0, 0, s, size, color)
    else:
        pr.gold_title(c, s, 0, 0, size)
    c.restore()


def check_mark(c, x, y, s, ok=True, k=1.0):
    if k <= 0:
        return
    core.event(("check", ok), k)
    sc = back_out(k) * s
    with Local(c, x, y, sc):
        circle(c, 0, 0, 60, "#27ae60" if ok else "#c0392b", OUT, 8)
        if ok:
            c.drawPath(path_from([(-28, 2), (-8, 24), (30, -22)], False), P("#ffffff", stroke=14))
        else:
            line(c, -24, -24, 24, 24, "#ffffff", 14)
            line(c, 24, -24, -24, 24, "#ffffff", 14)


# =====================================================================================  SAHNELER
def cold_open(c, W, H, x):
    t = x.t
    erupt = x.k(3, 1.2)
    back = x.k(4, 0.8)
    g = erupt * (1 - back)
    z, fx, fy = x.cam({-1: (1.0, 960, 540), 0: (1.08, 960, 520), 1: (1.9, 560, 700), 2: (1.35, 1250, 420),
                       3: (0.62, 1150, 110), 4: (1.7, 560, 690)}, 1.1)
    sh = shake_amt(t, 18 * g)
    with Cam(c, W, H, z, fx, fy, shake=sh):
        town(c, W, H, x, t, dark=0.25 * g, orange=0.8 * g, grow=g, crowd=7, crowd_pose="run" if g > 0.5 else "walk",
             crowd_expr="scared" if g > 0.5 else "neutral", birds=3 if g < 0.2 else 0, vglow=g, pumice=g * 0.4)
        # fırın tezgâhı
        rect(c, 380, GROUND - 40, 330, 100, "#8b5a2b", r=8)
        for i in range(5):
            pr.bread(c, 420 + i * 62, GROUND - 52, 26)
        if back < 0.5:
            baker(c, 560, GROUND + 135, 0.95, t, expr="shock" if g > 0.4 else ("worried" if x.li >= 2 else "happy"),
                  pose="arms_up" if g > 0.4 else ("idle" if x.li < 1 else "hold"),
                  look=(0.6, -0.8) if x.li >= 2 else (0.2, 0))
        else:
            baker(c, 560, GROUND + 135, 0.95, t, expr="worried", pose="shrug", look=(0, 0.1))
        if 1 <= x.li < 3:
            for i in range(3):
                yy = GROUND - 120 - ((t * 40 + i * 30) % 90)
                c.drawPath(path_from([(470 + i * 60 + 10 * math.sin(t * 3 + yy * 0.05), yy + 30),
                                      (470 + i * 60 - 10 * math.sin(t * 3 + yy * 0.05), yy)], False),
                           P("#ffffff", 180, stroke=5))
        if x.li == 2:
            qmarks(c, 1300, 200, t, 3, 1.4)
    if g > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#ff3d00", int(50 * g)))
    k = x.k(0, 0.6, 0.3) * (1 - x.k(1, 0.4))
    pop_title(c, "MS 79", W / 2, 260, 190, k)
    pop_title(c, "POMPEİİ", W / 2, 390, 70, k, ribbon=True)
    k5 = x.k(4, 0.5, 0.4)
    pop_title(c, "HAYATTA KALABİLİR MİYDİN?", W / 2, 180, 64, k5, ribbon=True)


def title(c, W, H, x):
    t = x.t
    k1 = ease_out(prog(t, 0.0, 0.5))
    # sağ yarı: Vezüv (turuncu)
    c.save()
    split = path_from([(W * 0.52, -10), (W * 0.47, H * 0.35), (W * 0.55, H * 0.55), (W * 0.49, H + 10),
                       (W + 10, H + 10), (W + 10, -10)], True)
    c.clipPath(split, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeWH(W, H), P(shader=rad_grad(W * 0.8, H * 0.3, W * 0.7, ["#ffd27a", "#f08a2a", "#b4441c"])))
    for i in range(16):
        a = i * math.pi / 8 + t * 0.1
        poly(c, [(W * 0.8, H * 0.35), (W * 0.8 + math.cos(a) * 1800, H * 0.35 + math.sin(a) * 1800),
                 (W * 0.8 + math.cos(a + 0.12) * 1800, H * 0.35 + math.sin(a + 0.12) * 1800)], "#ffffff", None, a=40)
    pr.vesuvius(c, W * 0.8, H + 40, 900, 430, t, burnt=0.6, glow=1.0, vines=False)
    pr.eruption(c, W * 0.8 + 10, H + 40 - 425, 520, t, 1.0, 0.6, 0, 1.0, False)
    tag(c, W * 0.86, H - 120, "VEZÜV", 46)
    c.restore()
    # sol yarı: şehir (lacivert)
    c.save()
    inv = path_from([(-10, -10), (W * 0.52, -10), (W * 0.47, H * 0.35), (W * 0.55, H * 0.55), (W * 0.49, H + 10),
                     (-10, H + 10)], True)
    c.clipPath(inv, doAntiAlias=True)
    c.translate(-W * 0.5 * (1 - k1), 0)
    pr.sky(c, W, H, "#1b2540", "#3b4a72")
    for i in range(30):
        circle(c, hash01(i, 3) * W * 0.5, hash01(i, 4) * H * 0.5, 2 + 2 * hash01(i, 5), "#ffffff", None, a=180)
    pr.house(c, 20, H - 120, 300, 300, "#7d6a8a", "#4a3050", "#5a3a4a", windows=2)
    pr.house(c, 360, H - 120, 260, 240, "#8a7a6a", "#5a3a30", "#6a3a2a", windows=1)
    rect(c, -20, H - 120, W * 0.6, 200, "#3a3448")
    baker(c, W * 0.25, H - 60, 1.25, t, expr="shock", pose="arms_up", look=(0.9, -0.5), label=False)
    tag(c, W * 0.25, H - 40, "SEN", 46)
    c.restore()
    c.drawPath(path_from([(W * 0.52, -10), (W * 0.47, H * 0.35), (W * 0.55, H * 0.55), (W * 0.49, H + 10)], False),
               P("#fff3c4", stroke=14))
    k2 = prog(t, 0.35, 0.9)
    pop_title(c, "MS 79", W / 2, 250, 230, k2)
    k3 = prog(t, 0.7, 1.2)
    pop_title(c, "POMPEİİ'DE YAŞASAYDIN?", W / 2, 400, 74, k3, ribbon=True)
    k4 = prog(t, 3.3, 3.9)
    if k4 > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#000000", int(140 * k4)))
        pr.hourglass(c, W / 2, H / 2 - 40, 1.2 * back_out(k4), t, crack=prog(t, 3.6, 4.3))
        text(c, "ZAMAN KIRIĞI", W / 2, H / 2 + 230, 90 * back_out(k4), "#ffd24a", "title", outline=OUT, ow=12)


def city(c, W, H, x):
    t = x.t
    li = x.li
    if li <= 3:
        z, fx, fy = x.cam({-1: (1.0, 960, 540), 0: (1.0, 960, 560), 1: (1.9, 700, 760), 2: (1.15, 960, 560),
                           3: (1.55, 1190, 860)}, 1.0)
        with Cam(c, W, H, z, fx, fy):
            town(c, W, H, x, t, crowd=8, birds=2)
            rain = x.k(3, 1.0)
            if rain > 0:
                c.drawRect(skia.Rect.MakeLTRB(-100, GROUND + 60, W + 100, GROUND + 260), P("#4aa3d8", int(120 * rain)))
                for i in range(20):
                    xx = (i * 97 + t * 160) % (W + 200) - 100
                    line(c, xx, GROUND + 90 + (i % 4) * 40, xx + 40, GROUND + 90 + (i % 4) * 40, "#ffffff", 4,
                         a=int(150 * rain))
                step = (t * 0.7) % 1
                crowd_person(c, 1150 + step * 80, GROUND + 70 + 52 * min(2, int(step * 3)), 0.5, 4, t, pose="walk",
                             flip=False)
            baker(c, 700, GROUND + 135, 0.95, t, expr="happy" if li >= 1 else "neutral",
                  pose="hands_hips" if li == 1 else "idle")
        stat = x.k(0, 0.5, 1.5) * (1 - x.k(1, 0.3))
        pr.stat_card(c, W - 360, 260, "~11.000", "POMPEİİ NÜFUSU", stat)
        k2 = x.k(2, 0.5, 0.3) * (1 - x.k(3, 0.3))
        pr.stat_card(c, W / 2, 250, "30+", "FIRIN BULUNDU", k2)
        if k2 > 0:
            for i in range(5):
                kk = x.k(2, 0.3, 0.6 + i * 0.12)
                if kk > 0:
                    pr.bread(c, W / 2 - 240 + i * 120, 440, 40 * back_out(kk))
        return
    # duvar yazıları yakın çekim
    z = 1.0 + 0.02 * x.since(4)
    with Cam(c, W, H, z):
        rect(c, -40, -40, W + 80, H + 80, "#d9c49a", None)
        pr.graffiti_wall(c, 60, 170, W - 120, 780, t, reveal=x.k(4, 4.0))
        crowd_person(c, 1660, 1010, 0.95, 3, t, pose="write", expr="happy", flip=True, look=(-0.8, -0.3))
    tr = x.k(5, 0.5, 0.2)
    if tr > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#000000", int(90 * tr)))
        speech(c, W / 2 - 80, 860, 1400, ["“Ey duvar, bu kadar saçmalığı taşıyıp", "hâlâ yıkılmamana şaşıyorum!”"],
               56, (520, 60), tr)
    pop_title(c, "ROMA'NIN SOSYAL MEDYASI", W / 2, 110, 62, x.k(4, 0.5, 0.2), ribbon=True)


def thermo(c, W, H, x):
    t = x.t
    z, fx, fy = x.cam({-1: (1.0, 960, 540), 0: (1.0, 960, 540), 1: (1.65, 960, 470), 2: (1.05, 960, 520)}, 1.0)
    with Cam(c, W, H, z, fx, fy):
        pr.sky(c, W, H, "#5fb8ec", "#d6f0ff")
        rect(c, -50, 120, W + 100, 700, "#e9c48f")
        rect(c, -50, 520, W + 100, 280, "#a8342b")
        pr.tiles_roof(c, 0, 130, W, 60)
        pr.amphora_shelf(c, 520, 420, 6, 0.8)
        rect(c, 470, 180, 980, 90, "#f7efdc", r=12)
        text(c, "THERMOPOLIVM", W / 2, 248, 66, "#a8342b", "serif")
        crowd_person(c, 960, 640, 0.85, 21, t, pose="idle", expr="happy", look=(0, 0.3))
        pr.thermopolium(c, 580, 790, 760, t)
        pr.street(c, W, 790, 300, t, stones=False)
        for i, (px, fl) in enumerate(((300, False), (1640, True), (1460, True))):
            crowd_person(c, px, 940, 0.8, 40 + i, t, pose="idle", expr="happy", flip=fl, look=(0.8 if not fl else -0.8, 0))
        if x.li >= 1:
            labels = [("SICAK YEMEK", 650), ("ŞARAP", 805), ("GARUM SOS", 960), ("MERCİMEK", 1115), ("PEYNİR", 1270)]
            for i, (s, lx) in enumerate(labels):
                kk = x.k(1, 0.35, 0.3 + i * 0.25)
                if kk > 0:
                    with Local(c, lx, 575, 0.6 * back_out(kk)):
                        tag(c, 0, 0, s, 34, bg="#fffdf6", fg=OUT, rot=-4 + 3 * (i % 2))
    pop_title(c, "ROMA'NIN FAST FOOD'U", W / 2, 120, 64, x.k(0, 0.5, 2.0) * (1 - x.k(1, 0.3)), ribbon=True)
    pr.stat_card(c, W - 330, 330, "~80", "THERMOPOLİUM BULUNDU", x.k(2, 0.5, 0.6))


def bakery(c, W, H, x):
    t = x.t
    li = x.li
    z, fx, fy = x.cam({-1: (1.0, 960, 540), 0: (1.0, 960, 540), 1: (1.55, 520, 600), 2: (1.35, 560, 620),
                       3: (1.2, 640, 520), 4: (1.6, 1120, 640), 5: (2.2, 1120, 560), 6: (1.9, 470, 620)}, 1.1)
    night = 1.0 - x.k(1, 2.0)
    with Cam(c, W, H, z, fx, fy):
        rect(c, -100, -100, W + 200, H + 200, "#c9a47a")
        for row in range(14):
            for k in range(22):
                rect(c, k * 96 - 60 + (row % 2) * 48, row * 60 - 20, 88, 52,
                     shade("#c08e60", 0.1 * hash01(k + row * 31, 8) - 0.05), shade("#c08e60", -0.3), 2, r=4)
        # pencere
        wx, wy = 820, 140
        rect(c, wx, wy, 260, 200, mix("#7ec8f0", "#1b2540", night), OUT, 8, r=10)
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(wx + 4, wy + 4, 252, 192), doAntiAlias=True)
        if night > 0.3:
            circle(c, wx + 190, wy + 60, 30, "#f7efdc", None, a=int(255 * night))
            for i in range(6):
                circle(c, wx + 30 + hash01(i, 7) * 200, wy + 30 + hash01(i, 8) * 140, 3, "#ffffff", None,
                       a=int(255 * night))
        else:
            pr.vesuvius(c, wx + 130, wy + 210, 300, 120, t, vines=False)
        c.restore()
        rect(c, wx, wy, 260, 200, None, OUT, 8, r=10)
        bars = x.k(3, 0.6) * (1 - x.k(4, 0.5))
        if bars > 0:
            for i in range(6):
                line(c, wx + 22 + i * 43, wy - 200 * (1 - bars), wx + 22 + i * 43, wy + 200 - 200 * (1 - bars),
                     "#3b3b3b", 14)
        rect(c, -100, 900, W + 200, 300, "#8f7a64")
        pr.oven(c, 1560, 900, 1.15, t, 1.0)
        pr.mill(c, 330, 900, 1.25, t)
        pr.mill(c, 700, 900, 1.05, t + 1.3)
        # eşek değirmen etrafında
        dph = t * 0.6
        dx = 330 + 230 * math.sin(dph)
        front = math.cos(dph) > 0
        if li >= 2:
            if not front:
                pass
            donkey(c, dx, 905, 0.75, flip=math.cos(dph) < 0, t=t)
            crowd_person(c, 900 + 8 * math.sin(t * 2), 905, 0.7, 77, t, pose="push", expr="sad", flip=True)
        # tezgâh
        rect(c, 880, 760, 400, 40, "#a8723d", r=6)
        rect(c, 900, 800, 30, 100, "#7a4f28")
        rect(c, 1230, 800, 30, 100, "#7a4f28")
        n = int(clamp(x.since(4) * 2.5, 0, 5)) if li >= 4 else 2
        for i in range(n):
            pr.bread(c, 930 + i * 72, 745, 30)
        bk = dict(expr="neutral", pose="idle")
        if li == 0:
            bk = dict(expr="sad", pose="idle")
        elif li >= 4:
            bk = dict(expr="happy", pose="knead")
        baker(c, 1210, 905, 0.95, t, look=(0.2, 0.6) if li >= 4 else (0.3, 0), **bk)
        if li == 0:
            lx, ly = 1180, 560
            circle(c, lx, ly, 160, None, None, shader=rad_grad(lx, ly, 160, [C("#ffd27a", 150), C("#ffd27a", 0)]))
            ellipse(c, lx, ly + 20, 34, 14, "#c9a24a")
            poly(c, [(lx - 6, ly + 8), (lx, ly - 24 - 4 * math.sin(t * 10)), (lx + 6, ly + 8)], "#ffcf5a", None)
            text(c, "Z", 1160 + 10 * math.sin(t * 2), 520 - (t * 30) % 60, 50, "#ffffff", "title", outline=OUT, ow=8)
    if night > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#0b1030", int(120 * night)))
    pr.stat_card(c, W - 330, 230, "2023", "PARMAKLIKLI FIRIN", x.k(3, 0.5, 0.4) * (1 - x.k(4, 0.3)))
    if li == 5:
        k = x.k(5, 0.5)
        c.drawRect(skia.Rect.MakeWH(W, H), P("#140a06", int(185 * k)))
        with Local(c, W / 2, H / 2 - 30, 1.0):
            circle(c, 0, 0, 420, None, None, shader=rad_grad(0, 0, 420, [C("#ffcf7a", int(90 * k)), C("#ffcf7a", 0)]))
            pr.bread(c, 0, 0, 220 * back_out(k))
            if x.k(5, 0.3, 0.9) > 0:
                kk = back_out(x.k(5, 0.4, 0.9))
                circle(c, 0, 0, 70 * kk, "#8a5a2b", OUT, 6)
                text(c, "CELER", 0, 12 * kk, 34 * kk, "#f7d774", "serif")
        pop_title(c, "MARKA!", W / 2, 190, 100, x.k(5, 0.4, 1.6), ribbon=True)
    if li == 6:
        pop_title(c, "VOLKANİK TAŞ", 480, 160, 64, x.k(6, 0.5, 0.3), ribbon=True)


def vesuvius_scene(c, W, H, x):
    t = x.t
    li = x.li
    z, fx, fy = x.cam({-1: (1.0, 960, 540), 0: (1.0, 960, 520), 1: (1.8, 760, 720), 2: (1.15, 960, 560),
                       3: (1.0, 960, 540)}, 1.2)
    with Cam(c, W, H, z, fx, fy):
        pr.sky(c, W, H, "#4fa8e0", "#d6f0ff")
        pr.sun(c, 260, 170, 70, t)
        pr.clouds(c, W, t, 90, 4, 10)
        pr.vesuvius(c, 960, 940, 1900, 760, t, smoke=0.0)
        tag(c, 960, 140, "VEZÜV", 70)
        pr.hills(c, W, 930, "#8fb85f", 25, 8)
        # bağ
        for i in range(4):
            gx = 560 + i * 120
            line(c, gx, 900, gx, 760, "#6b4a2b", 8)
            for k in range(3):
                circle(c, gx - 20 + k * 20, 780 + (k % 2) * 16, 22, "#4f7a2e", OUT, 4)
            for k in range(6):
                circle(c, gx - 10 + (k % 3) * 10, 820 + (k // 3) * 14, 8, "#7b3f8c", OUT, 2)
        pr.amphora(c, 1080, 960, 0.9, "#c66a3d")
        pr.amphora(c, 1160, 960, 0.8, "#b85c35")
        crowd_person(c, 900, 990, 0.7, 55, t, pose="hold", expr="happy")
        if li >= 2:
            for i in range(3):
                crowd_person(c, 1350 + i * 140, 1000, 0.6, 60 + i, t, pose="idle", expr="happy", look=(-0.5, -0.8))
            qmarks(c, 1500, 640, t, 3, 1.0)
    if li == 3:
        k = x.k(3, 0.5)
        with Local(c, W / 2, H / 2 + 40, back_out(k) if k > 0 else 0.001):
            rect(c, -470, -260, 940, 500, "#f3e3c3", OUT, 8, r=20)
            rect(c, -500, -280, 60, 540, "#d9c49a", OUT, 6, r=30)
            rect(c, 440, -280, 60, 540, "#d9c49a", OUT, 6, r=30)
            text(c, "LATİNCE SÖZLÜK", 0, -170, 54, "#a8342b", "title")
            text(c, "MONS  =  DAĞ", 0, -50, 64, OUT, "serif")
            text(c, "IGNIS  =  ATEŞ", 0, 50, 64, OUT, "serif")
            text(c, "YANARDAĞ  =  ???", 0, 160, 64, OUT, "serif")
            if x.k(3, 0.3, 1.5) > 0:
                line(c, -330, 140, 330, 140, "#c0392b", 12)


def quake62(c, W, H, x):
    t = x.t
    li = x.li
    q = x.k(1, 0.3) * (1 - x.k(2, 0.6))
    sh = shake_amt(t, 26 * q)
    if li == 4:
        sh = shake_amt(t, 5 + 3 * math.sin(t * 2))
    z, fx, fy = x.cam({-1: (1.0, 960, 540), 0: (1.05, 960, 540), 1: (1.0, 960, 560), 2: (1.25, 760, 640),
                       3: (1.1, 960, 600), 4: (1.3, 1000, 640)}, 1.0)
    dmg = x.k(1, 1.2)
    with Cam(c, W, H, z, fx, fy, shake=sh):
        town(c, W, H, x, t, crowd=0 if li == 1 else 5, damaged=dmg, scaffold=li >= 2, smoke=0,
             crowd_pose="walk" if li != 1 else "idle")
        pr.temple(c, 1040, GROUND, 520, 520, collapsed=x.k(1, 1.5))
        if 1 <= li:
            for i in range(8):
                pr.smoke_puffs(c, 200 + i * 220, GROUND, t + i, 3, 1.4, "#d8cbb8", 160, int(200 * q), seed=i)
        if li == 1:
            for i in range(5):
                crowd_person(c, 200 + i * 360, GROUND + 135, 0.62, 90 + i, t, pose="panic_run", expr="scared")
        if li >= 2:
            for i in range(3):
                crowd_person(c, 300 + i * 500 + 40 * math.sin(t + i), GROUND + 135, 0.62, 120 + i, t, pose="hold",
                             expr="determined")
                rect(c, 300 + i * 500 + 40 * math.sin(t + i) - 30, GROUND + 135 - 190 * 0.62, 60, 36, "#c9bfae", OUT, 4)
        if li >= 3:
            baker(c, 760, GROUND + 135, 0.9, t, expr="worried" if li == 4 else "neutral",
                  pose="hands_hips" if li == 3 else "shrug", sweat=li == 4)
    pop_title(c, "MS 62", W / 2, 230, 170, x.k(1, 0.5) * (1 - x.k(2, 0.3)))
    pop_title(c, "DEPREM!", W / 2, 360, 70, x.k(1, 0.5, 0.3) * (1 - x.k(2, 0.3)), ribbon=True)
    pr.stat_card(c, W - 380, 250, "17 YIL", "HÂLÂ TAMİRDE", x.k(3, 0.5) * (1 - x.k(4, 0.3)))
    if li == 4:
        pop_title(c, "KÜÇÜK SARSINTILAR...", W / 2, 140, 56, x.k(4, 0.5, 0.3), ribbon=True, color="#7a5c3a")


def date(c, W, H, x):
    t = x.t
    li = x.li
    pr.sky(c, W, H, "#f3e3c3", "#e9c48f")
    for i in range(12):
        f = (t * 0.12 + hash01(i, 5)) % 1
        if li >= 2:
            lx = hash01(i, 6) * W + 80 * math.sin(t + i)
            ly = f * (H + 100) - 50
            with Local(c, lx, ly, 1.0, rot=t * 60 + i * 40):
                ellipse(c, 0, 0, 22, 12, ["#d35400", "#e67e22", "#c0392b"][i % 3], OUT, 3)
    if li <= 0:
        # takvim
        k = x.k(0, 0.6)
        with Local(c, W / 2, H / 2 + 30, back_out(k) if k > 0 else 0.001):
            rect(c, -330, -300, 660, 600, "#fffdf6", OUT, 8, r=20)
            rect(c, -330, -300, 660, 130, "#c0392b", OUT, 8, r=20)
            text(c, "MS 79", 0, -205, 70, "#ffffff", "title")
            text(c, "?", 0, 150, 300, "#2a1a10", "title")
        return
    # duvar + kömür yazısı
    rect(c, 0, 0, W, H, "#e3cfa6", None, a=255)
    for i in range(40):
        circle(c, hash01(i, 71) * W, hash01(i, 72) * H, 4 + 10 * hash01(i, 73), "#d1bb8e", None)
    rv = x.k(1, 2.0, 1.0)
    s = "XVI K NOV"
    text(c, s[:int(len(s) * rv)], W * 0.3, H * 0.62, 120, "#2b2b2b", "serif", a=220)
    if rv > 0:
        tag(c, W * 0.3, H * 0.62 + 90, "KÖMÜRLE YAZILMIŞ NOT", 34, bg="#2a1a10")
    # kartlar
    k1 = x.k(1, 0.5)
    with Local(c, W * 0.74, H * 0.35, back_out(k1) if k1 > 0 else 0.001, rot=4):
        rect(c, -260, -120, 520, 240, "#fffdf6", OUT, 8, r=16)
        text(c, "24 AĞUSTOS", 0, 30, 74, OUT, "title")
        if x.k(2, 0.4) > 0:
            kk = x.k(2, 0.4)
            line(c, -220, -60, -220 + 440 * kk, 60, "#c0392b", 16)
    pr.stat_card(c, W * 0.3, 230, "2018", "YENİ KANIT", x.k(1, 0.5, 2.5) * (1 - x.k(2, 0.3)))
    k2 = x.k(2, 0.5, 0.6)
    if k2 > 0:
        with Local(c, W * 0.74, H * 0.7, back_out(k2), rot=-3):
            rect(c, -260, -110, 520, 220, "#ffd24a", OUT, 8, r=16)
            text(c, "17 EKİM →", 0, -10, 64, OUT, "title")
            text(c, "PATLAMA EKİM'DE?", 0, 70, 44, "#a8342b", "title")
    if li >= 3:
        k3 = x.k(3, 0.5)
        for i in range(3):
            kk = x.k(3, 0.4, i * 0.25)
            if kk > 0:
                pr.pomegranate(c, 260 + i * 110, 300, 45 * back_out(kk))
        if k3 > 0:
            crowd_person(c, 300, 1000, 0.9 * back_out(k3), 5, t, pose="idle", expr="happy", cloak="#6a4a8a")


def eruption_scene(c, W, H, x):
    t = x.t
    li = x.li
    rum = x.k(1, 0.4) * (1 - x.k(2, 2.5))
    g = x.k(2, 3.5)
    sh = shake_amt(t, 14 * rum + 10 * g * (1 - x.k(3, 2)))
    if li <= 1:
        z, fx, fy = x.cam({-1: (1.0, 960, 540), 0: (1.7, 600, 720), 1: (1.3, 800, 620)}, 1.0)
        with Cam(c, W, H, z, fx, fy, shake=sh):
            town(c, W, H, x, t, crowd=6, birds=4 if li == 0 else 0)
            if li == 1:
                for i in range(8):
                    f = x.since(1) * 0.5
                    bx = 400 + i * 160 + f * 400
                    by_ = 600 - f * 500 - i * 20
                    p = skia.Path()
                    p.moveTo(bx - 16, by_ - 6 * math.sin(t * 20 + i))
                    p.quadTo(bx - 8, by_ - 8, bx, by_)
                    p.quadTo(bx + 8, by_ - 8, bx + 16, by_ - 6 * math.sin(t * 20 + i))
                    c.drawPath(p, P(OUT, stroke=4))
            rect(c, 380, GROUND - 40, 330, 100, "#8b5a2b", r=8)
            for i in range(5):
                pr.bread(c, 420 + i * 62, GROUND - 52, 26)
            baker(c, 560, GROUND + 135, 0.95, t, expr="happy" if li == 0 else "worried",
                  pose="hold" if li == 0 else "idle", look=(0.6, -0.4) if li == 1 else (0.2, 0))
        if li == 1:
            pr.clock(c, W - 230, 250, 140, 13.0 - 1 + ease(x.k(1, 1.5)), "13:00")
        else:
            pop_title(c, "SABAH", W - 260, 140, 70, x.k(0, 0.5, 0.4), ribbon=True, color="#3d6b8a")
        return
    if li in (2, 4):
        z, fx, fy = x.cam({2: (0.62, 1150, 110), 4: (0.78, 1000, 170)}, 1.2)
        with Cam(c, W, H, z, fx, fy, shake=sh):
            town(c, W, H, x, t, crowd=8, crowd_pose="panic_run" if g > 0.3 else "idle", crowd_expr="scared",
                 grow=g if li == 2 else 1.0, orange=0.5 * g, vglow=g)
            baker(c, 560, GROUND + 135, 0.95, t, expr="shock", pose="arms_up", look=(0.7, -0.9))
        if li == 4:
            k = x.k(4, 0.6, 0.4)
            if k > 0:
                with Local(c, 290, 450, back_out(k)):
                    rect(c, -220, -330, 440, 520, "#fffdf6", OUT, 8, r=20)
                    line(c, 0, 150, 0, -60, "#8b5a2b", 26)
                    for i in range(7):
                        circle(c, -150 + i * 50, -150 - 50 * math.sin(i / 6 * math.pi), 70, "#4f7a2e", OUT, 5)
                    text(c, "ÇAM AĞACI", 0, 120, 44, OUT, "title")
        return
    # li == 3 : yükseklik karşılaştırması
    with Cam(c, W, H, 1.0, shake=sh):
        pr.sky(c, W, H, "#2a3f6a", "#e8a25a")
        for i in range(30):
            circle(c, hash01(i, 3) * W, hash01(i, 4) * 300, 2, "#ffffff", None, a=120)
        pr.hills(c, W, 1000, "#5a4a42", 30, 2)
        pr.vesuvius(c, 760, 1040, 700, 200, t, burnt=0.7, vines=False)
        pr.eruption(c, 770, 845, 800, t, 1.0, 0.9, 0, 1.0)
        bx = 1450
        line(c, bx, 1040, bx, 120, "#ffffff", 8)
        for i, km in enumerate((10, 20, 30)):
            yy = 1040 - (i + 1) * 290
            line(c, bx - 30, yy, bx + 30, yy, "#ffffff", 8)
            text(c, f"{km} km", bx + 50, yy + 18, 50, "#ffffff", "title", "left", outline=OUT, ow=8)
        kk = x.k(3, 0.6, 2.0)
        if kk > 0:
            px = 1150 + 120 * math.sin(t * 0.5)
            py = 750
            with Local(c, px, py, 0.9 * back_out(kk)):
                ellipse(c, 0, 0, 120, 24, "#f4f6f8", OUT, 5)
                poly(c, [(-20, -6), (30, -70), (55, -70), (20, 0)], "#d8dde2", OUT, 4)
                poly(c, [(-20, 8), (30, 70), (55, 70), (20, 6)], "#d8dde2", OUT, 4)
                poly(c, [(-110, -4), (-130, -50), (-100, -50), (-80, -8)], "#c0392b", OUT, 4)
                for i in range(4):
                    circle(c, 40 - i * 30, -4, 6, "#5b6b7b", None)
            text(c, "YOLCU UÇAĞI ~10 km", px, py + 90, 36, "#ffffff", "black", outline=OUT, ow=8)
        pop_title(c, "30+ KM", 760, 160, 120, x.k(3, 0.5, 0.5))


def pumice_scene(c, W, H, x):
    t = x.t
    li = x.li
    if li == 2:
        pr.sky(c, W, H, "#3b3431", "#6b625b")
        pr.bay_map(c, 460, 150, 1.0, t, ash=x.k(2, 3.0), wind=x.k(2, 0.6, 0.3), pulse="Pompeii",
                   show=["Misenum", "Napoli", "Herculaneum", "Vezüv", "Pompeii", "Stabiae"])
        pop_title(c, "RÜZGÂR GÜNEYDOĞUYA", W / 2, 100, 54, x.k(2, 0.5, 0.2), ribbon=True)
        return
    dark = 0.0
    if li >= 3:
        dark = 0.55 + 0.35 * x.k(3, 3.0)
    ash = 0.0 if li < 4 else 0.25 + 0.25 * x.k(4, 4.0)
    z, fx, fy = x.cam({-1: (1.0, 960, 540), 0: (1.25, 860, 620), 1: (1.0, 960, 540), 3: (1.1, 960, 580),
                       4: (1.4, 900, 620)}, 1.0)
    with Cam(c, W, H, z, fx, fy):
        town(c, W, H, x, t, crowd=7, crowd_pose="panic_run", crowd_expr="scared", grow=1.0, orange=0.6,
             dark=dark, pumice=0, ash=ash, vglow=1.0, torches=1.0 if li >= 3 else 0)
        if li == 4:
            rf = x.k(4, 0.6, 2.5)
            # çöken çatı
            with Local(c, 1460, GROUND - 300 + 160 * ease(rf), 1.0, rot=12 * rf):
                pr.tiles_roof(c, -160, 0, 320, 46)
            for i in range(3):
                pr.smoke_puffs(c, 1460 + i * 60, GROUND - 120, t + i, 3, 1.3, "#bdb5ad", 120, int(220 * rf), seed=i)
        baker(c, 640, GROUND + 135, 0.95, t, expr="scared", pose="cower" if li < 3 else "arms_up", look=(0, -1),
              sooty=ash)
    pr.pumice(c, W, H, t, 0.5 + 0.6 * x.k(0, 2.0) + (0.6 if li >= 1 else 0), size=1.3)
    if dark:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#0b0706", int(90 * dark)))
    if li == 1:
        k = x.k(1, 0.6, 0.3)
        with Local(c, W / 2, H / 2, 1.0):
            circle(c, 0, 0, 300 * k, "#000000", None, a=int(120 * k))
            if k > 0:
                s_ = back_out(k)
                poly(c, [(-180 * s_, -40 * s_), (-90 * s_, -150 * s_), (60 * s_, -160 * s_), (190 * s_, -60 * s_),
                         (170 * s_, 90 * s_), (30 * s_, 150 * s_), (-150 * s_, 110 * s_)], "#e3ddd3", OUT, 8,
                     smooth=True)
                for i in range(18):
                    ellipse(c, (hash01(i, 90) - 0.5) * 280 * s_, (hash01(i, 91) - 0.5) * 200 * s_,
                            (8 + 14 * hash01(i, 92)) * s_, (6 + 10 * hash01(i, 93)) * s_, "#9c958d", None)
        pop_title(c, "SÜNGERTAŞI", W / 2, 180, 80, x.k(1, 0.5, 0.6), ribbon=True, color="#6b5f57")
    if li == 4:
        pr.stat_card(c, W - 360, 240, "15 cm", "HER SAAT", x.k(4, 0.5, 0.3))
    if li == 3:
        pop_title(c, "GÜNDÜZ VAKTİ KARANLIK", W / 2, 140, 58, x.k(3, 0.5, 0.6), ribbon=True, color="#3b3431")


def choice(c, W, H, x):
    t = x.t
    li = x.li
    focus = 0.0
    if li == 1:
        focus = -x.k(1, 0.6)
    elif li == 2:
        focus = x.k(2, 0.6)
    mid = W / 2 - focus * W * 0.18
    # sol: KAÇ
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 0, mid, H))
    pr.sky(c, W, H, "#2f6b3a", "#9fd08a")
    pr.hills(c, W, 900, "#5f8f3a", 40, 4)
    rect(c, -20, 900, W, 200, "#8b7a5a")
    run = x.since(1) if li >= 1 else 0
    bx = mid * 0.45 + (math.sin(t * 0.8) * 30)
    baker(c, bx, 1000, 1.0, t, expr="determined", pose="run", label=False)
    rect(c, bx - 120, 860 - 10, 70, 60, "#8b5a2b", OUT, 5, r=10)
    for i in range(4):
        line(c, bx - 160 - i * 60, 780 + i * 40, bx - 260 - i * 60, 780 + i * 40, "#ffffff", 8, a=150)
    text(c, "KAÇ", mid * 0.5, 210, 170, "#ffffff", "title", outline=OUT, ow=16, depth=10, depth_color="#1e4d27")
    c.restore()
    # sağ: KAL
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(mid, 0, W, H))
    pr.sky(c, W, H, "#5a1e1a", "#c0392b")
    rx = mid + (W - mid) * 0.5
    pr.house(c, rx - 260, 1000, 520, 520, "#e9c48f", "#8b3a2e", "#7a3a28", door=False, windows=0)
    rect(c, rx - 130, 640, 260, 220, "#3b2a22", OUT, 8, r=10)
    baker(c, rx, 900, 0.8, t, expr="worried", pose="idle", label=False, look=(0, -0.6))
    rect(c, rx - 130, 640, 260, 220, None, OUT, 8, r=10)
    line(c, rx, 640, rx, 860, OUT, 8)
    pr.pumice(c, W, H, t, 0.5, seed=8)
    text(c, "KAL", rx, 210, 170, "#ffffff", "title", outline=OUT, ow=16, depth=10, depth_color="#5a1e1a")
    c.restore()
    line(c, mid, -10, mid, H + 10, "#fff3c4", 16)
    if li == 0:
        k = x.k(0, 0.5, 0.5)
        if k > 0:
            circle(c, mid, H / 2, 110 * back_out(k), "#2a1a10", "#ffd24a", 8)
            text(c, "?", mid, H / 2 + 50 * back_out(k), 150 * back_out(k), "#ffd24a", "title")
    if li >= 3:
        k = x.k(3, 0.5)
        pr.stat_card(c, W * 0.25, H * 0.62, "ÇOĞUNLUK", "İLK SAATLERDE KAÇTI", k, size=90)
        pr.stat_card(c, W * 0.75, H * 0.62, "YÜZLERCE", "KİŞİ KALDI", x.k(3, 0.5, 2.2), size=90)
    if li == 4:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#000000", int(150 * x.k(4, 0.4))))
        items = [("EVİNİ KORUMAK", "#c0392b"), ("YAŞLI / HASTA", "#8e44ad"), ("BEKLEMEK", "#2c3e50")]
        for i, (s_, col) in enumerate(items):
            kk = x.k(4, 0.4, 0.3 + i * 1.6)
            if kk > 0:
                with Local(c, W * (0.2 + 0.3 * i), H * 0.55, back_out(kk)):
                    rect(c, -250, -230, 500, 400, "#fffdf6", OUT, 8, r=24)
                    crowd_person(c, 0, 90, 0.75, 200 + i, t,
                                 pose=["hands_hips", "idle", "think"][i], expr=["determined", "sad", "worried"][i],
                                 old=(i == 1), hair_style="bald" if i == 1 else "short", beard="white" if i == 1 else None)
                    pr.ribbon(c, 0, 210, s_, 40, col)


PLINY = dict(skin="#f0c09a", tunic="#7a2e2e", hair="#cfc9bf", hair_style="bald", old=True, beard=None,
             cloak="#b0302a", trim="#d9a441")
YPLINY = dict(skin="#f5d0ae", tunic="#3d6b8a", hair="#3b2416", hair_style="curly", trim="#f2cc8f")


def pliny_scene(c, W, H, x):
    t = x.t
    li = x.li
    if li <= 2:
        z, fx, fy = x.cam({-1: (1.0, 960, 540), 0: (1.0, 960, 540), 1: (1.6, 520, 620), 2: (1.0, 960, 540)}, 1.0)
        with Cam(c, W, H, z, fx, fy):
            pr.sky(c, W, H, "#c8743a", "#f0b36a")
            pr.sea(c, W, 640, H, t)
            pr.vesuvius(c, 1480, 645, 520, 200, t, burnt=0.6, vines=False)
            pr.eruption(c, 1484, 448, 380, t, 1.0, 0.42, 0, 1.0)
            if li == 2:
                f = x.since(2) * 0.08
                for k in range(3):
                    pr.ship(c, 700 + k * 260 + f * 900, 760 + k * 60, 0.55, t + k)
            # teras
            rect(c, -40, 760, 720, 400, "#e3cfa6")
            for i in range(6):
                rect(c, 40 + i * 110, 690, 26, 80, "#f7efe0", OUT, 4)
            rect(c, 20, 670, 640, 26, "#f1e6cf", r=6)
            person(c, 330, 1000, 1.05, t=t, look=(0.8, -0.3), pose="point" if li == 2 else ("hold" if li == 1 else "think"),
                   expr="determined" if li == 2 else "neutral", label="YAŞLI PLİNİUS", **PLINY)
            if li == 1:
                rect(c, 300, 800, 120, 70, "#f3e3c3", OUT, 5, r=8)
                line(c, 315, 820, 400, 820, OUT, 3)
                line(c, 315, 840, 380, 840, OUT, 3)
            if li == 2:
                crowd_person(c, 560, 1010, 0.85, 301, t, pose="hold", expr="scared", flip=True)
                rect(c, 470, 820, 60, 44, "#fffdf6", OUT, 4, r=4)
        if li == 1:
            pop_title(c, "DOĞA BİLİMCİ & YAZAR", 1250, 140, 54, x.k(1, 0.5, 0.6), ribbon=True, color="#3d6b8a")
        if li == 0:
            pop_title(c, "MİSENUM", W / 2, 120, 64, x.k(0, 0.5, 0.4), ribbon=True, color="#3d6b8a")
        if li == 2:
            pop_title(c, "KURTARMA OPERASYONU", W / 2, 120, 60, x.k(2, 0.5, 2.0), ribbon=True)
        return
    if li in (3, 4):
        pr.sky(c, W, H, "#3b3431", "#6b625b")
        pr.bay_map(c, 460, 150, 1.0, t, ash=1.0, fleet=x.k(3, 5.0), pulse="Stabiae" if li == 4 else None)
        if li == 3:
            pop_title(c, "İLK BÜYÜK AFET KURTARMASI?", W / 2, 100, 54, x.k(3, 0.5, 0.3), ribbon=True)
        else:
            pop_title(c, "STABİAE", W / 2, 100, 60, x.k(4, 0.5, 0.3), ribbon=True, color="#3b3431")
        return
    # genç Plinius
    z, fx, fy = x.cam({5: (1.0, 960, 540), 6: (1.7, 760, 640)}, 1.0)
    with Cam(c, W, H, z, fx, fy):
        pr.sky(c, W, H, "#5a3a3a", "#b06a3a")
        pr.sea(c, W, 640, H, t, "#4a6a80", "#22384a")
        pr.vesuvius(c, 1480, 645, 520, 200, t, burnt=0.8, vines=False)
        pr.eruption(c, 1484, 448, 380, t, 1.0, 0.42, 0, 1.0, dark=0.5)
        rect(c, -40, 760, 900, 400, "#d9c49a")
        rect(c, 560, 830, 300, 30, "#8b5a2b", r=6)
        rect(c, 590, 860, 24, 160, "#6b4a2b")
        rect(c, 810, 860, 24, 160, "#6b4a2b")
        person(c, 470, 1010, 1.0, t=t, pose="write", expr="sad", look=(0.9, -0.2), label="GENÇ PLİNİUS (17)", **YPLINY)
        rect(c, 600, 800, 140, 34, "#a8723d", OUT, 4, r=4)
    if li == 6:
        k = x.k(6, 0.6, 0.3)
        with Local(c, 1320, 560, back_out(k) if k > 0 else 0.001, rot=3):
            rect(c, -330, -330, 660, 660, "#f3e3c3", OUT, 8, r=12)
            text(c, "C. PLINIVS TACITO SVO S.", 0, -240, 34, "#a8342b", "serif")
            for i in range(8):
                ww = 480 - 60 * hash01(i, 44)
                line(c, -ww / 2, -170 + i * 52, ww / 2, -170 + i * 52, "#6b5a4a", 6)
            text(c, "TEK GÖRGÜ TANIĞI", 0, 270, 50, "#2a1a10", "title")


def night(c, W, H, x):
    t = x.t
    li = x.li
    if li <= 1:
        z, fx, fy = x.cam({-1: (1.0, 960, 540), 0: (1.05, 960, 560), 1: (1.45, 1300, 640)}, 1.0)
        ash = 0.45 + 0.3 * x.k(1, 4.0)
        with Cam(c, W, H, z, fx, fy):
            town(c, W, H, x, t, crowd=5, crowd_pose="panic_run", crowd_expr="scared", grow=1.0, dark=0.85,
                 vglow=1.0, ash=ash, torches=1.0, sunv=0)
            if li == 1:
                yy = GROUND - 220 + 30 * math.sin(t * 2)
                crowd_person(c, 1300, yy + 60, 0.62, 400, t, pose="arms_up", expr="scared")
                rect(c, 1240, GROUND - 270, 120, 110, None, "#ffcf5a", 6, r=8)
        pr.pumice(c, W, H, t, 1.2, size=1.2, color="#bdb5ad")
        if li == 1:
            pr.stat_card(c, W - 360, 220, "DİZ BOYU", "SÜNGERTAŞI", x.k(1, 0.5, 0.5), size=90)
        return
    # sütun çöküyor
    col = x.k(2, 5.0, 1.5)
    with Cam(c, W, H, 1.0 + 0.05 * x.since(2) / 6, 960, 540):
        pr.sky(c, W, H, "#120d0c", "#3a221a")
        pr.vesuvius(c, 960, 1000, 1500, 420, t, burnt=1.0, glow=1.0, vines=False)
        pr.eruption(c, 965, 590, 560, t, 1.0, 1.0, collapse=col, glow=1.0, dark=0.6)
        rect(c, -20, 980, W + 40, 200, "#2a2220")
    if col > 0.2:
        pop_title(c, "BULUT ÇÖKÜYOR!", W / 2, 140, 70, x.k(2, 0.5, 2.5), ribbon=True)


def flow(c, W, H, x):
    t = x.t
    li = x.li
    if li <= 1:
        f = x.k(0, 8.0) if li == 0 else 1.0
        with Cam(c, W, H, 1.0 + 0.04 * f, 960, 540, shake=shake_amt(t, 8)):
            pr.sky(c, W, H, "#1a1210", "#5a2e1a")
            pr.vesuvius(c, 960, 1000, 1700, 520, t, burnt=1.0, glow=1.0, vines=False)
            pr.eruption(c, 965, 482, 300, t, 1.0, 1.0, collapse=1.0, glow=1.0, dark=0.6)
            ff = f if li == 0 else 1.0
            for side in (-1, 1):
                pr.slope_flow(c, 965 + side * 40, 500, 965 + side * 860, 1010, clamp(ff * 1.25), t, 1.0, seed=3 + side)
            if li == 1:
                front = -300 + x.since(1) * 260
                pr.pyroclastic(c, W, H, front, t, 1080)
        pop_title(c, "PİROKLASTİK AKINTI", W / 2, 140, 76, x.k(0, 0.5, 1.0) * (1 - x.k(1, 0.3)), ribbon=True)
        if li == 1:
            pr.stat_card(c, W * 0.3, 300, "YÜZLERCE °C", "SICAKLIK", x.k(1, 0.5, 0.8), size=100)
            pr.stat_card(c, W * 0.7, 300, "100+ km/s", "HIZ", x.k(1, 0.5, 3.0), size=100)
        return
    if li == 2:
        with Cam(c, W, H, 1.0 + 0.02 * x.since(2), 960, 540):
            pr.sky(c, W, H, "#1a1210", "#5a2e1a")
            pr.sea(c, W, 900, H, t, "#2a3a48", "#121c24")
            pr.boathouse(c, 380, 900, 6, 190, 260)
            for i in range(6):
                if i % 2 == 0:
                    for k in range(3):
                        crowd_person(c, 440 + i * 190 + k * 40, 900, 0.32, 500 + i * 3 + k, t, pose="cower",
                                     expr="scared")
            front = -200 + x.since(2) * 90
            pr.pyroclastic(c, W, H, front, t, 900)
        pop_title(c, "HERCULANEUM", W / 2, 120, 64, x.k(2, 0.5, 0.2), ribbon=True)
        pr.stat_card(c, W - 330, 330, "~300", "İSKELET BULUNDU", x.k(2, 0.5, 2.5))
        return
    if li in (3, 4):
        front = W + 300 - x.since(3) * 160 if li == 3 else W - 650 - ease(x.k(4, 2.2)) * (W + 300)
        with Cam(c, W, H, 1.0, shake=shake_amt(t, 6 if li == 3 else 14)):
            town(c, W, H, x, t, crowd=0, grow=1.0, collapse=1.0, dark=0.6, ash=0.75, vglow=0.6, sunv=0, torches=0.5,
                 show_street=True)
            baker(c, 560, GROUND + 135, 0.95, t, expr="scared", pose="cower", look=(1, 0), sooty=0.8)
            pr.pyroclastic(c, W, H, front, t, GROUND + 260, from_left=False)
        if li == 3:
            pop_title(c, "ERTESİ SABAH", W / 2, 140, 64, x.k(3, 0.5, 0.2), ribbon=True, color="#3b3431")
        if li == 4:
            w_ = x.k(4, 1.6, 1.2)
            c.drawRect(skia.Rect.MakeWH(W, H), P("#ff8a2a", int(110 * w_)))
            c.drawRect(skia.Rect.MakeWH(W, H), P("#0a0605", int(255 * x.k(4, 1.8, 2.8))))
        return
    # sonrası: gömülü şehir
    k = x.k(5, 2.0)
    with Cam(c, W, H, 1.0 + 0.03 * x.since(5), 960, 540):
        pr.sky(c, W, H, "#3a3634", "#8a827c")
        pr.vesuvius(c, 1300, 760, 1300, 420, t, burnt=1.0, smoke=1.0, vines=False, ash=1.0)
        for i in range(5):
            rect(c, 300 + i * 180, 700, 26, 120, "#d8ccb4", OUT, 4)
        pr.ash_ground(c, W, 840, 140, "#9a938c")
        pr.pumice(c, W, H, t * 0.3, 0.25, size=0.8, color="#cfc8bf")
    c.drawRect(skia.Rect.MakeWH(W, H), P("#000000", int(200 * (1 - k))))


def verdict(c, W, H, x):
    t = x.t
    li = x.li
    if li <= 1:
        pr.sky(c, W, H, "#6a6460", "#d8b48a")
        pr.vesuvius(c, 300, 760, 900, 330, t, burnt=0.8, vines=False, smoke=1.0)
        pr.eruption(c, 305, 760 - 330 * 0.99, 600, t, 1.0, 0.55, 0, 0.6, False, dark=0.3)
        pr.hills(c, W, 860, "#7f9f5a", 50, 2)
        rect(c, -20, 860, W + 40, 300, "#a08a64")
        for i in range(6):
            circle(c, 900 + i * 190, 850, 40, "#5f8f3a", OUT, 4)
        if li == 0:
            baker(c, W / 2, 1000, 1.1, t, expr="worried", pose="think", look=(0, -0.3))
            qmarks(c, W / 2 + 60, 360, t, 3, 1.2)
        else:
            run = x.since(1)
            bx = 700 + (run * 160) % (W + 400) - 200
            baker(c, bx, 1000, 1.0, t, expr="determined", pose="run")
            check_mark(c, W - 260, 260, 1.4, True, x.k(1, 0.5, 2.5))
            pop_title(c, "ERKEN KAÇTIYSAN", W / 2, 140, 64, x.k(1, 0.5, 0.3), ribbon=True, color="#27ae60")
        return
    if li == 2:
        pr.sky(c, W, H, "#2a3f6a", "#5f7fa8")
        pr.MAP_PTS.update({"Cumae": (60, 210), "Puteoli": (215, 245)})
        pr.bay_map(c, 460, 150, 1.0, t, show=["Cumae", "Puteoli", "Misenum", "Napoli", "Vezüv", "Pompeii"],
                   pulse="Pompeii")
        with Local(c, 460, 150, 1.0):
            for i, nm in enumerate(("Napoli", "Puteoli", "Cumae")):
                k = x.k(2, 1.2, 0.5 + i * 0.8)
                if k > 0:
                    ax, ay = pr.MAP_PTS["Pompeii"]
                    bx, by = pr.MAP_PTS[nm]
                    mx, my = (ax + bx) / 2, min(ay, by) - 160
                    pts = []
                    for j in range(int(30 * k) + 2):
                        u = min(k, j / 30)
                        pts.append(((1 - u) ** 2 * ax + 2 * (1 - u) * u * mx + u * u * bx,
                                    (1 - u) ** 2 * ay + 2 * (1 - u) * u * my + u * u * by))
                    c.drawPath(path_from(pts, False), P("#ffffff", stroke=14))
                    c.drawPath(path_from(pts, False), P("#27ae60", stroke=7))
                    circle(c, pts[-1][0], pts[-1][1], 12, "#27ae60", OUT, 4)
        pop_title(c, "YENİ HAYAT", W / 2, 90, 60, x.k(2, 0.5, 0.2), ribbon=True, color="#27ae60")
        return
    if li == 3:
        pr.sky(c, W, H, "#1a1210", "#3a2a22")
        pr.house(c, W / 2 - 330, 1000, 660, 600, "#6a5a4a", "#3a2a22", "#4a3a33", windows=2)
        pr.pumice(c, W, H, t, 1.0, color="#9c958d")
        check_mark(c, W - 260, 260, 1.4, False, x.k(3, 0.5, 1.5))
        pop_title(c, "EVDE KALDIYSAN", W / 2, 140, 64, x.k(3, 0.5, 0.3), ribbon=True)
        return
    pr.sky(c, W, H, "#2a2220", "#5a4a42")
    pr.stat_card(c, W / 2, H / 2, "1.100+", "KİŞİNİN KALINTISI BULUNDU", x.k(4, 0.6, 0.3), size=150)


def rediscovery(c, W, H, x):
    t = x.t
    li = x.li
    if li <= 2:
        z, fx, fy = x.cam({-1: (1.0, 960, 540), 0: (1.0, 960, 540), 1: (1.0, 960, 540), 2: (1.35, 900, 640)}, 1.0)
        with Cam(c, W, H, z, fx, fy):
            pr.sky(c, W, H, "#5fb8ec", "#d6f0ff")
            pr.sun(c, 1650, 150, 60, t)
            pr.vesuvius(c, 1500, 470, 900, 300, t, vines=False)
            dig = x.k(1, 4.0) if li >= 1 else 0
            # toprak kesiti
            rect(c, -20, 470, W + 40, 620, "#a08a64")
            for k in range(5):
                rect(c, -20, 520 + k * 110, W + 40, 6, "#8f7a55", None)
            for i in range(6):
                pr.house(c, 140 + i * 290, 1040, 250, 260, "#b9a88a", "#8a6a5a", "#8a6a5a", windows=1, door=True)
            ys = 470 + 330 * dig
            rect(c, -20, ys, W + 40, 1045 - ys, "#a49d96", None, a=225 if li == 0 else 200)
            line(c, -20, ys, W + 20, ys, OUT, 4)
            if li == 0:
                rect(c, -20, 440, W + 40, 40, "#6a994e")
            if li == 0:
                for i in range(8):
                    line(c, 100 + i * 230, 440, 100 + i * 230, 410, "#4f7a2e", 8)
                    circle(c, 100 + i * 230, 400, 16, "#e3c75a", OUT, 3)
                crowd_person(c, 1200, 450, 0.55, 600, t, pose="walk", expr="happy")
            else:
                for i in range(3):
                    crowd_person(c, 300 + i * 420, ys + 6, 0.6, 610 + i, t, pose="shovel", expr="determined")
                person(c, 1600, ys + 6, 0.7, t=t, tunic="#3d405b", hat="tricorn", pose="point", expr="happy",
                       look=(-0.8, 0.4), flip=True)
            if li == 2:
                rect(c, 820, 700, 200, 120, "#2a201b", OUT, 5, r=40)
                person(c, 640, 1000, 1.0, t=t, tunic="#26262c", hat="tophat", beard="full", pose="point",
                       expr="shock", look=(0.8, 0.2), label="FIORELLI", trim="#ffffff")
        yrs = {0: ("~1500 YIL", "UNUTULDU"), 1: ("1748", "KAZILAR BAŞLIYOR"), 2: ("1863", "BOŞLUKLAR!")}[li if li >= 0 else 0]
        if li >= 0:
            pr.stat_card(c, 330, 220, yrs[0], yrs[1], x.k(li, 0.5, 0.3))
        return
    if li == 3:
        pr.sky(c, W, H, "#2a2a30", "#4a4a55")
        rect(c, 160, 360, W - 320, 560, "#cfe8f0", OUT, 8, a=60, r=12)
        rect(c, 120, 900, W - 240, 80, "#6b4a2b", r=6)
        for i in range(3):
            k = x.k(3, 0.6, 0.8 + i * 0.7)
            if k > 0:
                with alpha_layer(c, k):
                    pr.plaster_figure(c, 520 + i * 450, 900, 1.2, i)
        pop_title(c, "ALÇI KALIPLAR", W / 2, 170, 70, x.k(3, 0.5, 0.2), ribbon=True, color="#6b6b75")
        return
    if li == 4:
        pr.sky(c, W, H, "#2a1a10", "#5a3a22")
        n = int(clamp(x.since(4) / 3.2, 0, 1) * 81)
        for i in range(n):
            r_, k_ = divmod(i, 14)
            pr.bread(c, 240 + k_ * 112, 300 + r_ * 112, 46, burnt=0.9)
        pr.stat_card(c, W / 2, 140, str(max(n, 1)), "EKMEK BULUNDU", x.k(4, 0.4), size=110)
        return
    k = x.k(5, 1.0)
    pr.sky(c, W, H, "#1a0f0a", "#3a2418")
    circle(c, W / 2, H / 2, 600, None, None, shader=rad_grad(W / 2, H / 2, 600, [C("#ffcf7a", int(120 * k)),
                                                                              C("#ffcf7a", 0)]))
    rect(c, W / 2 - 420, H / 2 + 160, 840, 70, "#6a1e1e", OUT, 6, r=12)
    pr.bread(c, W / 2, H / 2 + 30, 200, burnt=0.85)
    with alpha_layer(c, 0.35 * k):
        baker(c, W / 2 + 520, H + 80, 1.3, t, expr="sad", pose="idle", label=False, look=(-0.8, 0.2))


def today(c, W, H, x):
    t = x.t
    li = x.li
    if li <= 1:
        if li <= 0:
            pr.sky(c, W, H, "#5fb8ec", "#d6f0ff")
            pr.clouds(c, W, t, 100, 4, 12)
            pr.vesuvius(c, 960, 860, 1500, 520, t, smoke=0.6, vines=False)
            pr.modern_city(c, W, 900, t)
            rect(c, -20, 896, W + 40, 200, "#6c6c6c")
            for i in range(10):
                rect(c, i * 220 + ((t * 120) % 220) - 220, 980, 120, 12, "#f7efdc", None)
            pr.stat_card(c, 330, 230, "1944", "SON PATLAMA", x.k(0, 0.5, 1.5))
            pop_title(c, "HÂLÂ AKTİF", W - 380, 160, 64, x.k(0, 0.5, 0.8), ribbon=True)
        else:
            pr.sky(c, W, H, "#2a3f6a", "#5f7fa8")
            pr.bay_map(c, 460, 150, 1.0, t, red_zone=x.k(1, 1.2), show=["Napoli", "Vezüv", "Pompeii"])
            pr.stat_card(c, W - 300, 560, "~600.000", "KIRMIZI BÖLGEDE", x.k(1, 0.5, 1.2), size=80)
        return
    pr.sky(c, W, H, "#f3e3c3", "#e9c48f")
    for i in range(16):
        a = i * math.pi / 8 + t * 0.05
        poly(c, [(W / 2, H * 0.55), (W / 2 + math.cos(a) * 1600, H * 0.55 + math.sin(a) * 1600),
                 (W / 2 + math.cos(a + 0.13) * 1600, H * 0.55 + math.sin(a + 0.13) * 1600)], "#ffffff", None, a=60)
    if li == 2:
        baker(c, W / 2, 1000, 1.15, t, expr="happy", pose="shrug", look=(0, 0.2))
        k1 = x.k(2, 0.5, 1.0)
        k2 = x.k(2, 0.5, 1.6)
        for kk, s_, col, px in ((k1, "KAÇ", "#27ae60", W * 0.2), (k2, "KAL", "#c0392b", W * 0.8)):
            if kk > 0:
                with Local(c, px, 520, back_out(kk)):
                    rect(c, -200, -110, 400, 220, col, OUT, 8, r=40)
                    text(c, s_, 0, 45, 130, "#ffffff", "title", outline=OUT, ow=12)
        k3 = x.k(2, 0.5, 4.0)
        if k3 > 0:
            speech(c, W / 2, 330, 760, ["YORUMLARA YAZ!"], 60, (0, 60), k3)
        return
    # abone
    baker(c, W * 0.22, 1000, 1.0, t, expr="happy", pose="wave", look=(0.6, 0))
    k = x.k(3, 0.5, 0.2)
    if k > 0:
        with Local(c, W * 0.6, 470, back_out(k)):
            press = 0.92 if 1.6 < x.since(3) < 1.9 else 1.0
            c.scale(press, press)
            subbed = x.since(3) > 1.75
            rect(c, -330, -110, 660, 220, "#8a8a8a" if subbed else "#e62117", OUT, 8, r=110)
            text(c, "ABONE OLUNDU" if subbed else "ABONE OL", 0, 30, 84 if not subbed else 64, "#ffffff", "title")
        cx = W * 0.6 + 400 - 380 * ease(prog(x.since(3), 0.6, 1.6))
        cy = 710 - 230 * ease(prog(x.since(3), 0.6, 1.6))
        poly(c, [(cx, cy), (cx + 10, cy + 70), (cx + 26, cy + 52), (cx + 44, cy + 84), (cx + 56, cy + 78),
                 (cx + 38, cy + 46), (cx + 60, cy + 42)], "#ffffff", OUT, 5)
    k2 = x.k(3, 0.5, 2.5)
    if k2 > 0:
        pr.hourglass(c, W * 0.6 - 260, 800, 0.5 * back_out(k2), t, crack=1.0)
        text(c, "ZAMAN KIRIĞI", W * 0.6 + 70, 830, 72 * back_out(k2), "#2a1a10", "title")


SCENE_FUNCS = {
    "cold_open": cold_open, "title": title, "city": city, "thermo": thermo, "bakery": bakery,
    "vesuvius": vesuvius_scene, "quake62": quake62, "date": date, "eruption": eruption_scene,
    "pumice": pumice_scene, "choice": choice, "pliny": pliny_scene, "night": night, "flow": flow,
    "verdict": verdict, "rediscovery": rediscovery, "today": today,
}
