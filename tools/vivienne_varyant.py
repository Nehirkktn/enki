"""Vivienne telaffuz varyantları -> reel/odev/viv/<n>_<v>.wav  (v: a=düz, b=yazım, c=bağlam, d=bağlam+yazım)"""
import asyncio, pathlib, tempfile, subprocess
import numpy as np
from enki.tts import SR, read_wav, write_wav
import edge_tts
OUT = pathlib.Path(__file__).resolve().parents[1] / "reel" / "odev" / "viv"; OUT.mkdir(parents=True, exist_ok=True)
V = "fr-FR-VivienneMultilingualNeural"
ON = "Bugün hava çok güzel ve ben Türkçe konuşuyorum."
LINES = {"n00": ("Enki. Ödevi teslim ettim.", "Enki. Ödevi teslim ettim."),
         "n02": ("Birden fazla mı var?!", "Birden fazla mı var?!"),
         "n04": ("Ben ilkini yükledim.", "Ben ilkini yükledim."),
         "n06": ("Teslim saati?", "Teslim saati?"),
         "n08": ("Ama yedeğin vardır, değil mi?", "Ama yedeyin vardır, deyil mi?"),
         "n10": ("Vardı?", "Vardı?"),
         "n12": ("Hangisini gereksiz saydın?", "Hangisini gereksiz saydın?")}
async def tts(text):
    data = bytearray()
    async for ch in edge_tts.Communicate(text, V).stream():
        if ch["type"] == "audio": data += ch["data"]
    with tempfile.TemporaryDirectory() as td:
        mp3, wav = pathlib.Path(td) / "a.mp3", pathlib.Path(td) / "a.wav"; mp3.write_bytes(data)
        subprocess.run(["afconvert", str(mp3), str(wav), "-f", "WAVE", "-d", f"LEI16@{SR}", "-c", "1"], check=True)
        return read_wav(wav)
async def main():
    for n, (orig, fix) in LINES.items():
        for v, txt in (("a", orig), ("b", fix), ("c", ON + " " + orig), ("d", ON + " " + fix)):
            if v == "b" and fix == orig: continue
            if v == "d" and fix == orig: continue
            try: write_wav(OUT / f"{n}_{v}.wav", await tts(txt)); print("✓", n, v)
            except Exception as e: print("✗", n, v, e)
    print("Bitti.")
asyncio.run(main())
