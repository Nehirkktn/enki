"""Nehir'in sesini Chatterbox Multilingual ile klonlar, 'ödev fail' repliklerini üretir -> reel/odev/n*.wav
Referans: voices/nehir_ref/ içindeki ilk ses dosyası (wav/m4a/mp3, 10-60 sn). Yoksa sadece modeli indirir."""
import pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
REF_DIR = ROOT / "voices" / "nehir_ref"; OUT = ROOT / "reel" / "odev"; OUT.mkdir(parents=True, exist_ok=True)
import torch, torchaudio as ta
try:
    import perth
    if getattr(perth, "PerthImplicitWatermarker", None) is None:
        perth.PerthImplicitWatermarker = perth.DummyWatermarker  # setuptools eksikse filigransız devam
except Exception as e:
    print("perth uyarısı:", e)
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
dev = "mps" if torch.backends.mps.is_available() else "cpu"
print("cihaz:", dev, "— model yükleniyor (ilk sefer indirir, birkaç dakika)…")
try: model = ChatterboxMultilingualTTS.from_pretrained(device=dev)
except Exception as e: print("mps olmadı, cpu deneniyor:", e); dev = "cpu"; model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
refs = sorted([p for p in REF_DIR.iterdir() if p.suffix.lower() in (".wav", ".m4a", ".mp3", ".aac", ".caf", ".aiff")]) if REF_DIR.exists() else []
if not refs:
    print("\n✓ Model hazır. Referans ses yok: voices/nehir_ref/ klasörüne kaydını koyunca bunu tekrar çalıştır."); sys.exit(0)
ref = refs[0]; wav = pathlib.Path(tempfile.mkdtemp()) / "ref.wav"
subprocess.run(["afconvert", str(ref), str(wav), "-f", "WAVE", "-d", "LEI16@24000", "-c", "1"], check=True)
_w, _sr = ta.load(str(wav)); _w = _w[:, int(1.0 * _sr):int(19.0 * _sr)]; ta.save(str(wav), _w, _sr)  # ilk doğal paragraf (~18 sn)
print("referans:", ref.name)
LINES = [  # (dosya, metin, exaggeration, cfg)
    ("n00", "Enki. Ödevi teslim ettim.", 0.6, 0.5),
    ("n02", "Birden fazla mı var?!", 0.75, 0.45),
    ("n04", "Ben ilkini yükledim.", 0.5, 0.5),
    ("n06", "Teslim saati?", 0.5, 0.5),
    ("n08", "Ama yedeğin vardır, değil mi?", 0.7, 0.45),
    ("n10", "Vardı?!", 0.45, 0.5),
    ("n12", "Hangisini gereksiz saydın?", 0.6, 0.5),
]
for ad, metin, ex, cfg in LINES:
    w = model.generate(metin, language_id="tr", audio_prompt_path=str(wav), exaggeration=ex, cfg_weight=cfg)
    ta.save(str(OUT / f"{ad}.wav"), w.cpu(), model.sr); print("✓", ad, metin)
print("\nBitti. Claude'a 'hazır' yaz.")
