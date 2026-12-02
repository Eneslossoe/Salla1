# -*- coding: utf-8 -*-
"""Offline Türkçe seslendirme (Piper / tr_TR-fettah-medium).

- Altyazı metnindeki rakamları Türkçe sözcüklere çevirir (2018'de -> iki bin on sekizde).
- Yabancı özel isimler için okunuş düzeltmeleri uygular.
- Her satırı cümle cümle sentezler, cümle sınırlarını (altyazı zamanlaması için) döndürür.
"""
import hashlib
import os
import re
import wave

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt

SR = 44100
ONES = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
TENS = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]


def _under_1000(n):
    h, r = divmod(n, 100)
    t, o = divmod(r, 10)
    parts = []
    if h:
        parts.append("yüz" if h == 1 else ONES[h] + " yüz")
    if t:
        parts.append(TENS[t])
    if o:
        parts.append(ONES[o])
    return " ".join(parts)


def tr_number(n):
    n = int(n)
    if n == 0:
        return "sıfır"
    parts = []
    m, rest = divmod(n, 1_000_000)
    if m:
        parts.append(_under_1000(m) + " milyon")
    th, rest = divmod(rest, 1000)
    if th:
        parts.append("bin" if th == 1 else _under_1000(th) + " bin")
    if rest:
        parts.append(_under_1000(rest))
    return " ".join(parts)


PRON = [
    ("Pompeii", "Pompei"),
    ("thermopolium", "termopolyum"),
    ("Herculaneum", "Herkulaneum"),
    ("Stabiae", "Stabiye"),
    ("Cumae", "Kume"),
    ("Giuseppe Fiorelli", "Cuzeppe Fiyorelli"),
    ("Misenum", "Mizenum"),
    ("fast food", "fast fud"),
    ("Vezüv", "Vezüv"),
]


def normalize(text):
    s = text
    for a, b in PRON:
        s = s.replace(a, b)
    s = re.sub(r"\bMS\s+(\d+)", lambda m: "milattan sonra " + m.group(1), s)
    # saat 13:00 -> on üç ; 00:30 -> sıfır otuz
    def clock(m):
        h, mi = int(m.group(1)), int(m.group(2))
        w = tr_number(h) if h else "sıfır"
        return w if mi == 0 else w + " " + tr_number(mi)
    s = re.sub(r"\b(\d{1,2}):(\d{2})\b", clock, s)
    s = re.sub(r"(?<=\d)\.(?=\d{3}\b)", "", s)  # 1.100 -> 1100
    # sayı + kesme işareti + ek  -> sözcük+ek bitişik
    s = re.sub(r"(\d+)'(\w+)", lambda m: tr_number(m.group(1)) + m.group(2), s)
    s = re.sub(r"\d+", lambda m: tr_number(m.group(0)), s)
    s = s.replace("—", ",").replace(":", ",")
    return s


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p]


class Narrator:
    def __init__(self, model_dir, cache_dir, length_scale=0.9):
        from piper import PiperVoice, SynthesisConfig

        name = [f for f in os.listdir(model_dir) if f.endswith(".onnx")][0]
        self.voice = PiperVoice.load(os.path.join(model_dir, name),
                                     config_path=os.path.join(model_dir, name + ".json"))
        self.cfg = SynthesisConfig(length_scale=length_scale, noise_scale=0.6, noise_w_scale=0.8)
        self.cache = cache_dir
        self.ls = length_scale
        os.makedirs(cache_dir, exist_ok=True)
        self.hp = butter(2, 75, "highpass", fs=SR, output="sos")

    def _synth(self, sentence):
        key = hashlib.md5(f"{self.ls}|{sentence}".encode()).hexdigest()[:16]
        path = os.path.join(self.cache, key + ".wav")
        if not os.path.exists(path):
            with wave.open(path, "wb") as w:
                self.voice.synthesize_wav(normalize(sentence), w, syn_config=self.cfg)
        with wave.open(path) as w:
            sr = w.getframerate()
            x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        x = resample_poly(x, SR // 100, sr // 100).astype(np.float32)
        # sessizlikleri kırp
        env = np.abs(x)
        idx = np.where(env > 0.01)[0]
        if len(idx):
            a = max(0, idx[0] - int(0.03 * SR))
            b = min(len(x), idx[-1] + int(0.08 * SR))
            x = x[a:b]
        x = sosfilt(self.hp, x).astype(np.float32)
        return x

    def line(self, text, gap=0.28):
        """Bir satırı sentezle -> (audio, [(start_s, end_s, sentence), ...])"""
        chunks, marks, t = [], [], 0.0
        for i, sent in enumerate(split_sentences(text)):
            a = self._synth(sent)
            if i:
                chunks.append(np.zeros(int(gap * SR), np.float32))
                t += gap
            marks.append((t, t + len(a) / SR, sent))
            chunks.append(a)
            t += len(a) / SR
        audio = np.concatenate(chunks) if chunks else np.zeros(1, np.float32)
        return audio, marks
