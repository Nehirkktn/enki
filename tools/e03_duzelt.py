"""Enki e03 repliği için daha net okunuş varyantları -> reel/odev/e03_v1.wav, e03_v2.wav"""
import asyncio, pathlib
import numpy as np
from enki import tts
from enki.tts import SR, EnkiVoice, write_wav
tts.TON = {k: (dr, 0, gap) for k, (dr, _dv, gap) in tts.TON.items()}
tts.sentences = lambda text: [text]
def seviyele(pcm):
    x = pcm.astype(np.float32); r = float(np.sqrt((x ** 2).mean())) or 1.0
    x *= min(3200.0 / r, 0.95 * 32767 / (float(np.abs(x).max()) or 1.0)); return x.astype(np.int16)
V = {"e03_v1": "Ödev final, nokta, si es. Ve... ödev final, son, nokta, si es.",
     "e03_v2": "Ödev final nokta si es. Bir de, ödev final soon, nokta si es."}
async def main():
    out = pathlib.Path(__file__).resolve().parents[1] / "reel" / "odev"
    async def esit(text, rate, pitch, volume): return seviyele(await tts.edge_pcm(text, rate, pitch, volume))
    voice = EnkiVoice(synth=esit)
    for ad, t in V.items():
        pcm = seviyele(await voice.render(t)); write_wav(out / f"{ad}.wav", pcm); print("✓", ad)
    print("Bitti.")
asyncio.run(main())
