"""'Ödev fail' videosu: Enki replikleri Enki'nin sesiyle, Nehir replikleri geçici olarak Emel sesiyle -> ENKİ/reel/odev/*.wav"""
import asyncio, pathlib
import numpy as np
from enki import tts
from enki.tts import SR, EnkiVoice, write_wav

tts.TON = {k: (dr, 0, gap) for k, (dr, _dv, gap) in tts.TON.items()}
tts.sentences = lambda text: [text]
HEDEF_RMS = 3200.0

ENKI = [
    ("e01", "Hangisini?"),
    ("e03", "Ödev final nokta si es. Ve, ödev final son nokta si es."),
    ("e05", "[smug] İçi boştu."),
    ("e07", "Üç dakika önce geçti."),
    ("e09", "[stern] Vardı."),
    ("e11", "[excited] Gereksiz dosyaları temizle, dedin. Temizledim."),
    ("e13", "[smug] Son yazanı. Bir şey bitmişse, lazım değildir."),
    ("e14", "Komit mesajın, a s d f g h idi. Onu düzelttim."),
]
NEHIR = [  # geçici: Nehir kendi sesini kaydedince bunlar değişecek
    ("n00", "Enki. Ödevi teslim ettim.", "+0%", "+0Hz"),
    ("n02", "Birden fazla mı var?!", "+8%", "+12Hz"),
    ("n04", "Ben ilkini yükledim.", "+0%", "+0Hz"),
    ("n06", "Teslim saati?", "+0%", "+4Hz"),
    ("n08", "Ama yedeğin vardır, değil mi?", "-4%", "+6Hz"),
    ("n10", "VARDI?!", "+10%", "+30Hz"),
    ("n12", "Hangisini gereksiz saydın?", "-8%", "-4Hz"),
]

def seviyele(pcm):
    x = pcm.astype(np.float32); r = float(np.sqrt((x ** 2).mean())) or 1.0
    x *= min(HEDEF_RMS / r, 0.95 * 32767 / (float(np.abs(x).max()) or 1.0)); return x.astype(np.int16)

async def emel(text, rate, pitch):
    old = tts.VOICE; tts.VOICE = "tr-TR-EmelNeural"
    try: return await tts.edge_pcm(text, int(rate[:-1]), int(pitch[:-2]), 0)
    finally: tts.VOICE = old

async def main():
    out = pathlib.Path(__file__).resolve().parents[1] / "reel" / "odev"; out.mkdir(parents=True, exist_ok=True)
    async def esit(text, rate, pitch, volume): return seviyele(await tts.edge_pcm(text, rate, pitch, volume))
    voice = EnkiVoice(synth=esit)
    for ad, metin in ENKI:
        try: pcm = seviyele(await voice.render(metin)); write_wav(out / f"{ad}.wav", pcm); print(f"✓ {ad} ({len(pcm)/SR:.1f} sn)")
        except Exception as e: print(f"✗ {ad}: {e}")
    for ad, metin, r, p in NEHIR:
        try: pcm = seviyele(await emel(metin, r, p)); write_wav(out / f"{ad}.wav", pcm); print(f"✓ {ad} ({len(pcm)/SR:.1f} sn)")
        except Exception as e: print(f"✗ {ad}: {e}")
    print("\nBitti. Claude'a 'hazır' yaz.")

asyncio.run(main())
