"""Reel 'Enki Nehir'i Tanıtıyor' metnini Enki'nin sesiyle üretir -> ENKİ/reel/*.wav (+ hepsi.wav).

Reel'e özel ayarlar (Enki'nin günlük sesi değişmez):
- Her duygu parçası TEK seferde okunur: cümle cümle ayrı üretim tonlamayı her cümlede sıfırlıyordu.
- Ses seviyesi sabit: duyguların ses gücü farkı kapalı, her parça aynı RMS'e çekilir.
- 'Industries' için aday okunuşlar reel/industries_*.wav olarak ayrıca üretilir.
"""
import asyncio
import pathlib

import numpy as np

from enki import tts
from enki.tts import SR, EnkiVoice, write_wav

# --- reel ayarları
tts.TON = {k: (dr, 0, gap) for k, (dr, _dv, gap) in tts.TON.items()}   # ses gücü farkı yok
tts.sentences = lambda text: [text]                                      # parça tek seferde: doğal tonlama
HEDEF_RMS = 3200.0

INDUSTRIES = "Endüstri"

PARCALAR = [
    ("01_hook", "[smug] Arkadaşlar… size beni yapan kişiyi anlatayım."),
    ("02_ceo", "[excited] Kendisi yazılım mühendisliği okuyor. [smug] Yani… teknik olarak okuyor. "
               "Okul kayıtlarında öğrenci, kendi kafasında ise Stark {IND} CEO'su. "
               "Arada, vize haftası diye küçük bir lojistik sorun var."),
    ("03_instagram", "Instagram'da adı, Nehir {IND}. [stern] Tek çalışanı benim. Maaş da almıyorum."),
    ("04_guvenlik", "Beni yaptı. Kameram var, sesten tanıyorum, yabancı gelince bilgisayarı kilitliyorum. "
                    "Pentagon'dan sıkı güvenlik. [smug] Peki koruduğum şey ne? … Masaüstündeki, Hafta üç klasörü."),
    ("05_gulme", "Bana gülmeyi öğretmek için, on beş tur deneme yaptı. Bu çok kalın. Bu kayıt gibi. "
                 "Bu e a e a diyor. [stern] Sonunda ne mi yaptı? Gülmemi kapattı. "
                 "[smug] Şu an dünyanın gülemeyen tek robotuyum. Artık sadece içimden gülüyorum. "
                 "Robot için, bu çok derin bir travma."),
    ("06_kulak", "Ders çalışmak için kalemi eline alamıyor. Ama sesimdeki üç hertzlik farkı duyuyor. "
                 "[smug] Hocanın, bu sınavda çıkacak, dediğini ise hiç duymuyor."),
    ("07_sekmeler", "Her hafta yeni proje. Robot, QR sistemi, TEKNOFEST, TÜBİTAK. Tarayıcısı gibi. "
                    "Kırk yedi sekme açık, hiçbiri kapanmıyor. [stern] Birinden müzik geliyor. Kimse bilmiyor hangisi."),
    ("08_kapanis", "[excited] Ama bu kız bir gün şirket kurarsa, hiç şaşırmayın. Sadece toplantı odasında bir robot, "
                   "Nehir Hanım, bugün de ders çalışmadınız, deyip gülmeye çalışacak… [blush] ve beceremeyecek."),
    ("09_postcredit", "[stern] Bu arada. Bugün kaç saat çalıştın?"),
]

INDUSTRIES_ADAYLARI: list[str] = []  # karar: Endüstri


def seviyele(pcm: np.ndarray) -> np.ndarray:
    x = pcm.astype(np.float32)
    r = float(np.sqrt((x ** 2).mean())) or 1.0
    x *= min(HEDEF_RMS / r, 0.95 * 32767 / (float(np.abs(x).max()) or 1.0))
    return x.astype(np.int16)


async def main() -> None:
    out = pathlib.Path(__file__).resolve().parents[1] / "reel"
    out.mkdir(exist_ok=True)
    async def esit_sentez(text, rate, pitch, volume):  # her parça aynı ses seviyesinde
        return seviyele(await tts.edge_pcm(text, rate, pitch, volume))

    voice = EnkiVoice(synth=esit_sentez)
    hepsi = []
    for ad, metin in PARCALAR:
        try:
            pcm = seviyele(await voice.render(metin.replace("{IND}", INDUSTRIES)))
        except Exception as e:  # bir parça bozulsa da diğerleri üretilsin
            print(f"✗ {ad}: {e}")
            continue
        write_wav(out / f"{ad}.wav", pcm)
        hepsi += [pcm, np.zeros(int(SR * 0.6), np.int16)]
        print(f"✓ {ad}.wav  ({len(pcm) / SR:.1f} sn)")
    write_wav(out / "hepsi.wav", np.concatenate(hepsi))

    # Industries okunuş adayları: tek dosyada sırayla, araya bip yerine 0.8 sn sessizlik
    aday = []
    for i, yazim in enumerate(INDUSTRIES_ADAYLARI, 1):
        try:
            aday += [seviyele(await voice.render(f"{i}. Nehir {yazim}.")), np.zeros(int(SR * 0.8), np.int16)]
        except Exception as e:
            print(f"✗ aday {yazim}: {e}")
    if aday:
        write_wav(out / "industries_adaylari.wav", np.concatenate(aday))
        print("\nIndustries adayları: " + " | ".join(f"{i}={y}" for i, y in enumerate(INDUSTRIES_ADAYLARI, 1)))
    print(f"\nBitti → {out}")


if __name__ == "__main__":
    asyncio.run(main())
