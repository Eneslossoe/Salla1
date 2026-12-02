# -*- coding: utf-8 -*-
"""Reels / Shorts: Pompeii'de hayatta kalmak için 18 saatin var (dikey, < 60 sn)."""

TITLE = "Pompeii'de yaşasaydın, 18 saatin olurdu ⏳"

SCENES = [
    dict(id="r_hook", kind="r_hook", music="tension", trans="none", lead=0.15, lines=[
        "MS 79'da Pompeii'de yaşasaydın, hayatta kalmak için yaklaşık 18 saatin olurdu.",
    ]),
    dict(id="r_1300", kind="r_clock", clock=13.0, label="13:00", music="tension", trans="crack", lines=[
        "Saat 13:00. Vezüv patlıyor ve gökyüzüne 30 kilometrelik bir bulut yükseliyor.",
    ]),
    dict(id="r_pumice", kind="r_clock", clock=15.0, label="15:00", music="tension", trans="flash", lines=[
        "Kısa süre sonra gökten süngertaşı yağmaya başlıyor. Gündüz vakti ortalık kapkaranlık.",
    ]),
    dict(id="r_eve", kind="r_clock", clock=20.0, label="20:00", music="tension", trans="crack", lines=[
        "Akşam: Taşlar saatte 15 santim birikiyor ve damlar çökmeye başlıyor.",
    ]),
    dict(id="r_midnight", kind="r_clock", clock=0.5, label="00:30", music="climax", trans="flash", lines=[
        "Gece yarısı: Dev bulut çöküyor. Yüzlerce derecelik bir kül çığı Herculaneum'u yutuyor.",
    ]),
    dict(id="r_morning", kind="r_clock", clock=7.0, label="07:00", music="climax", trans="crack", lines=[
        "Sabaha karşı aynı çığ Pompeii'ye ulaşıyor. Şehirde kalan hiç kimse kurtulamıyor.",
    ]),
    dict(id="r_cta", kind="r_cta", music="sad", trans="fade", tail=2.4, lines=[
        "Peki sen ne yapardın? Hemen kaçar mıydın, yoksa evinde mi beklerdin? Yorumlara yaz!",
    ]),
]
