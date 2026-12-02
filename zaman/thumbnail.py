# -*- coding: utf-8 -*-
"""YouTube küçük resmi (1280x720) — kanalın 'YIL + ŞERİT + SEN vs RAKİP' formatında.

python -m zaman.thumbnail
"""
import os

import skia

from .core import ROOT
from .render import Ctx
from .scenes_pompeii import title


def main():
    W, H = 1920, 1080
    s = skia.Surface(W, H)
    c = s.getCanvas()
    x = Ctx(3.0, 4.8, [])
    x.scene = {"id": "title"}
    title(c, W, H, x)
    img = s.makeImageSnapshot()
    out = skia.Surface(1280, 720)
    oc = out.getCanvas()
    oc.drawImageRect(img, skia.Rect.MakeWH(1280, 720), skia.SamplingOptions(skia.FilterMode.kLinear))
    path = os.path.join(ROOT, "output", "pompeii_ms79_thumbnail.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.makeImageSnapshot().save(path, skia.kPNG)
    print(path)


if __name__ == "__main__":
    main()
