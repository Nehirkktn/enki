"""Nehir'in replikleri için hazır ses adayları -> reel/odev/aday/<ses>/n*.wav + karsilastirma.wav"""
import asyncio, pathlib, tempfile, subprocess
import numpy as np
from enki.tts import SR, read_wav, write_wav
import edge_tts
ROOT = pathlib.Path(__file__).resolve().parents[1]; OUT = ROOT / "reel" / "odev" / "aday"; OUT.mkdir(parents=True, exist_ok=True)
SESLER = [("1_Emel", "tr-TR-EmelNeural", "+0%", "+0Hz"),
          ("2_Ava", "en-US-AvaMultilingualNeural", "+0%", "+0Hz"),
          ("3_Emma", "en-US-EmmaMultilingualNeural", "+0%", "+0Hz"),
          ("4_Seraphina", "de-DE-SeraphinaMultilingualNeural", "+0%", "+0Hz"),
          ("5_Vivienne", "fr-FR-VivienneMultilingualNeural", "+0%", "+0Hz"),
          ("6_Emel_genc", "tr-TR-EmelNeural", "+6%", "+18Hz")]
LINES = [("n00", "Enki. Ödevi teslim ettim."), ("n02", "Birden fazla mı var?!"), ("n04", "Ben ilkini yükledim."),
         ("n06", "Teslim saati?"), ("n08", "Ama yedeğin vardır, değil mi?"), ("n10", "Vardı?"), ("n12", "Hangisini gereksiz saydın?")]
async def tts(text, voice, rate, pitch):
    data = bytearray()
    async for ch in edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).stream():
        if ch["type"] == "audio": data += ch["data"]
    with tempfile.TemporaryDirectory() as td:
        mp3, wav = pathlib.Path(td) / "a.mp3", pathlib.Path(td) / "a.wav"; mp3.write_bytes(data)
        subprocess.run(["afconvert", str(mp3), str(wav), "-f", "WAVE", "-d", f"LEI16@{SR}", "-c", "1"], check=True)
        return read_wav(wav)
async def main():
    hepsi = []
    for ad, v, r, p in SESLER:
        d = OUT / ad; d.mkdir(exist_ok=True)
        for k, (n, t) in enumerate(LINES):
            try:
                pcm = await tts(t, v, r, p); write_wav(d / f"{n}.wav", pcm)
                if k in (0, 4, 6): hepsi += [pcm, np.zeros(int(SR * 0.5), np.int16)]
            except Exception as e: print("✗", ad, n, e)
        hepsi.append(np.zeros(int(SR * 1.2), np.int16)); print("✓", ad)
    write_wav(OUT / "karsilastirma.wav", np.concatenate(hepsi)); print("\nBitti.")
asyncio.run(main())
