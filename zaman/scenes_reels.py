# -*- coding: utf-8 -*-
"""Dikey reels sahneleri (1080x1920). Uzun videonun dünyasını dikey kamerayla yeniden kullanır."""
import math

import skia

from . import core
from .core import (OUT, C, P, Cam, Local, circle, rect, poly, line, text, clamp, ease, back_out, prog, mix,
                   rad_grad, hash01, alpha_layer)
from .chars import person, crowd_person, tag
from . import props as pr
from .scenes_pompeii import town, baker, GROUND, pop_title, speech, shake_amt, vent_y

WW, WH = 1920, 1080  # dünya koordinatları
CAM = (1.25, 1180, 500)


def header(c, W, x, s="POMPEİİ: SON 18 SAAT"):
    k = clamp(x.t / 0.5) if x.scene["id"] == "r_hook" else 1.0
    pop_title(c, s, W / 2, 150, 60, k, ribbon=True)


def clock_badge(c, W, x, hours, label):
    k = back_out(clamp(x.t / 0.45))
    with Local(c, W - 190, 380, 0.85 * k if k > 0 else 0.001):
        prev = hours - 1.5
        h = prev + (hours - prev) * ease(clamp(x.t / 1.2))
        pr.clock(c, 0, 0, 120, h, label)


def r_hook(c, W, H, x):
    t = x.t
    g = ease(prog(t, 1.6, 4.5))
    z, fx, fy = CAM
    with Cam(c, W, H, z * (1 - 0.12 * g), fx, fy - 120 * g, shake=shake_amt(t, 10 * g)):
        town(c, WW, WH, x, t, crowd=7, grow=g, orange=0.6 * g, vglow=g, crowd_pose="panic_run" if g > 0.4 else "walk",
             crowd_expr="scared" if g > 0.4 else "neutral", birds=3 if g < 0.2 else 0)
        baker(c, 930, GROUND + 135, 1.0, t, expr="shock" if g > 0.3 else "happy",
              pose="arms_up" if g > 0.3 else "idle", look=(0.6, -0.8) if g > 0.3 else (0, 0.2))
    header(c, W, x)
    k = back_out(prog(t, 0.2, 0.8))
    if k > 0:
        core.event(("hook", 1), k)
        with Local(c, W / 2, 330, k):
            pr.gold_title(c, "MS 79", 0, 70, 150)


def r_clock(c, W, H, x):
    t = x.t
    sc = x.scene
    cid = sc["id"]
    z, fx, fy = CAM
    if cid == "r_1300":
        g = ease(prog(t, 0.2, 3.0))
        with Cam(c, W, H, z * (1 - 0.15 * g), fx, fy - 180 * g, shake=shake_amt(t, 8)):
            town(c, WW, WH, x, t, crowd=7, grow=g, orange=0.6 * g, vglow=1.0, crowd_pose="panic_run",
                 crowd_expr="scared")
            baker(c, 930, GROUND + 135, 1.0, t, expr="shock", pose="point", look=(0.8, -0.9))
        k = back_out(prog(t, 2.0, 2.6))
        if k > 0:
            with Local(c, 300, 560, k):
                pr.stat_card(c, 0, 0, "30 KM", "BULUT YÜKSEKLİĞİ", 1.0, size=80)
    elif cid == "r_pumice":
        d = 0.5 + 0.4 * ease(prog(t, 0, 3))
        with Cam(c, W, H, z, fx, fy):
            town(c, WW, WH, x, t, crowd=7, grow=1.0, orange=0.6, dark=d, vglow=1.0, crowd_pose="panic_run",
                 crowd_expr="scared", torches=1.0)
            baker(c, 930, GROUND + 135, 1.0, t, expr="scared", pose="cower", look=(0, -1))
        pr.pumice(c, W, H, t, 1.4, size=1.5)
    elif cid == "r_eve":
        with Cam(c, W, H, z, fx, fy):
            town(c, WW, WH, x, t, crowd=5, grow=1.0, dark=0.9, vglow=1.0, ash=0.55, crowd_pose="panic_run",
                 crowd_expr="scared", torches=1.0, sunv=0)
            rf = ease(prog(t, 1.8, 2.6))
            with Local(c, 1460, GROUND - 260 + 160 * rf, 1.0, rot=12 * rf):
                pr.tiles_roof(c, -160, 0, 320, 46)
            for i in range(3):
                pr.smoke_puffs(c, 1460 + i * 60, GROUND - 120, t + i, 3, 1.3, "#bdb5ad", 120, int(220 * rf), seed=i)
            baker(c, 930, GROUND + 135, 1.0, t, expr="scared", pose="arms_up", look=(0, -1), sooty=0.5)
        pr.pumice(c, W, H, t, 1.2, size=1.4, color="#bdb5ad")
        k = back_out(prog(t, 0.8, 1.4))
        if k > 0:
            with Local(c, 300, 560, k):
                pr.stat_card(c, 0, 0, "15 cm", "HER SAAT", 1.0, size=90)
    elif cid == "r_midnight":
        col = ease(prog(t, 0.0, 3.0))
        with Cam(c, W, H, 1.05, 960, 520, shake=shake_amt(t, 8)):
            pr.sky(c, WW, WH, "#120d0c", "#3a221a")
            pr.vesuvius(c, 960, 1000, 1700, 520, t, burnt=1.0, glow=1.0, vines=False)
            pr.eruption(c, 965, 482, 560, t, 1.0, 1.0, collapse=col, glow=1.0, dark=0.6)
            fl = ease(prog(t, 1.5, 5.0))
            for side in (-1, 1):
                pr.slope_flow(c, 965 + side * 40, 500, 965 + side * 860, 1010, fl, t, 1.0, seed=3 + side)
            rect(c, -400, 1000, WW + 800, 600, "#2a2220")
        k = back_out(prog(t, 2.5, 3.1))
        pop_title(c, "HERCULANEUM", W / 2, 1450, 70, k, ribbon=True)
    elif cid == "r_morning":
        front = WW + 500 - ease(prog(t, 0.0, 4.5)) * 1500
        with Cam(c, W, H, z, fx, fy, shake=shake_amt(t, 12)):
            town(c, WW, WH, x, t, crowd=0, grow=1.0, collapse=1.0, dark=0.6, ash=0.75, vglow=0.6, sunv=0,
                 torches=0.5)
            baker(c, 930, GROUND + 135, 1.0, t, expr="scared", pose="cower", look=(1, 0), sooty=0.8)
            pr.pyroclastic(c, WW, WH, front, t, GROUND + 260, from_left=False)
        dk = prog(t, x.dur - 1.6, x.dur - 0.2)
        if dk > 0:
            c.drawRect(skia.Rect.MakeWH(W, H), P("#0a0605", int(255 * dk)))
    header(c, W, x)
    clock_badge(c, W, x, sc["clock"], sc["label"])


def r_cta(c, W, H, x):
    t = x.t
    pr.sky(c, W, H, "#f3e3c3", "#e9c48f")
    for i in range(16):
        a = i * math.pi / 8 + t * 0.08
        poly(c, [(W / 2, H * 0.55), (W / 2 + math.cos(a) * 2400, H * 0.55 + math.sin(a) * 2400),
                 (W / 2 + math.cos(a + 0.13) * 2400, H * 0.55 + math.sin(a + 0.13) * 2400)], "#ffffff", None, a=60)
    baker(c, W / 2, 1500, 1.35, t, expr="happy", pose="shrug", look=(0, 0.2))
    for kk, s_, col, px in ((back_out(prog(t, 0.6, 1.1)), "KAÇ", "#27ae60", W * 0.2),
                            (back_out(prog(t, 1.0, 1.5)), "KAL", "#c0392b", W * 0.8)):
        if kk > 0:
            core.event(("cta", s_), kk)
            with Local(c, px, 1180, kk * 0.85):
                rect(c, -190, -100, 380, 200, col, OUT, 8, r=40)
                text(c, s_, 0, 42, 120, "#ffffff", "title", outline=OUT, ow=12)
    end = prog(t, x.dur - 2.4, x.dur - 1.9)
    if end > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P("#140c08", int(225 * end)))
        k = back_out(end)
        pr.hourglass(c, W / 2, 760, 1.1 * k, t, crack=end)
        text(c, "TAM VİDEO KANALDA", W / 2, 1120, 74 * k, "#ffffff", "title", outline=OUT, ow=12)
        text(c, "ZAMAN KIRIĞI", W / 2, 1260, 110 * k, "#ffd24a", "title", outline=OUT, ow=14, depth=8,
             depth_color="#8a4b12")
    else:
        header(c, W, x, "SEN NE YAPARDIN?")


SCENE_FUNCS = {"r_hook": r_hook, "r_clock": r_clock, "r_cta": r_cta}
