# Zaman Kırığı — video üretim hattı

"…olsaydın ne olurdu?" formatında, tamamen kod ile üretilen 2D çizgi film tarih videoları.
Harici servis yok: seslendirme, müzik, efektler ve animasyon bu depodaki kodla üretilir.

**Bu bölüm:** *MS 79 — Pompeii'de bir fırıncı olsaydın ne olurdu?*

| Çıktı | Dosya |
|---|---|
| Uzun video (1920×1080, ~9 dk) | `output/pompeii_ms79_uzun.mp4` (+ `.srt` altyazı) |
| Reels / Shorts (1080×1920, 50 sn) | `output/pompeii_ms79_reels.mp4` (+ `.srt`) |
| Küçük resim (1280×720) | `output/pompeii_ms79_thumbnail.png` |
| Başlık, açıklama, bölümler, etiketler | `output/youtube_metin.md` |

## Nasıl çalışır

- `zaman/script_pompeii.py`, `zaman/script_reels.py` — senaryo (sahne + anlatım satırları)
- `zaman/tts.py` — offline Türkçe seslendirme (Piper, `tr_TR-fettah-medium`), sayıları sözcüğe çevirir
- `zaman/audio.py` — prosedürel müzik (ruh haline göre: sakin, gizem, gerilim, doruk, hüzün) ve ses efektleri
- `zaman/core.py`, `chars.py`, `props.py` — Skia ile çizim: karakterler, Vezüv, patlama, şehir, harita…
- `zaman/scenes_pompeii.py`, `zaman/scenes_reels.py` — sahneler (satır bazlı kamera ve animasyonlar)
- `zaman/render.py` — zaman çizelgesi, altyazı, geçişler (çatlak / kayma / flaş), paralel render, miks, ffmpeg

## Yeniden üretmek

```bash
pip install piper-tts skia-python scipy numpy fonttools brotli
# Ses modeli (models/ klasörü git'e eklenmez):
mkdir -p models && cd models
curl -L -o v.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-tr_TR-fettah-medium.tar.bz2
tar xjf v.tar.bz2 && cd ..

python -m zaman.render pompeii          # uzun video
python -m zaman.render reels            # reels
python -m zaman.render pompeii --stills # her satırdan bir kontrol karesi
python -m zaman.thumbnail               # küçük resim
```

Yeni bir bölüm için: yeni bir `script_*.py` + `scenes_*.py` yazıp `render.py` içindeki `PROJECTS` sözlüğüne ekleyin.
