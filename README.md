<div align="center">

# Enki

**One brain, many bodies — a personal AI assistant that sees, listens, talks and acts.**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Claude API](https://img.shields.io/badge/LLM-Claude%20API-D97757)
![Ollama](https://img.shields.io/badge/fallback-Ollama-000000)
![Tests](https://img.shields.io/badge/pytest-54%20tests-0A9EDC?logo=pytest&logoColor=white)
![Status](https://img.shields.io/badge/status-active%20development-2EA44F)

<!-- DEMO: Enki'nin gözleri tepki verirken 5-10 sn kayıt → docs/demo.gif, sonra alttaki satırın yorumunu kaldır -->
<!-- <img src="docs/demo.gif" width="640" alt="Enki demo"> -->

</div>

Enki is a personal AI assistant built in Python with AI-assisted development (Claude). A single LLM-driven brain holds memory, personality and decisions, and speaks through several bodies: the Mac terminal, camera and microphone, an animated desktop face, and a phone.

## Architecture

```mermaid
flowchart LR
    subgraph Bodies
        T[Terminal]
        M[Microphone<br/>Whisper STT]
        C[Camera<br/>face recognition]
        P[Phone<br/>WebSocket]
    end
    subgraph Brain
        B[brain.py<br/>asyncio event queue]
        F[FSM<br/>idle · listening · thinking · speaking]
        L[LLM router<br/>Claude → Ollama failover]
        MEM[(Memory<br/>SQLite + embeddings)]
    end
    subgraph Output
        V[Voice<br/>edge-tts + emotion tone]
        E[Eyes<br/>desktop & phone]
        H[Hands<br/>tool calling on macOS]
    end
    T & M & C & P --> B
    B <--> F
    B <--> L
    B <--> MEM
    B --> V & E & H
```

## Features

| Area | What Enki does |
|---|---|
| **LLM integration** | Claude API as main model, local Ollama as fallback; failover classifies errors by HTTP status (permanent 4xx vs transient) |
| **Agent & tool calling** | Carries out tasks on the computer; risky actions need spoken confirmation |
| **Prompt engineering** | Persona with emotion tags that drive both voice tone and eye expressions |
| **Memory** | Long-term facts in SQLite, cosine-similarity recall over embeddings |
| **Perception** | Whisper speech-to-text, YuNet + SFace face recognition, speaker verification |
| **Identity & security** | Trusts sensors, not claims; guest mode and a password-protected lock for unknown people |
| **Multi-device** | WebSocket hub connects phone and desktop to the same brain, key-based auth for network clients |
| **Testing** | 54 pytest tests covering brain, bodies, security and voice |

**Next up:** RAG-based memory and evaluation sets for response quality.

## Quick start

```bash
pip install -r requirements.txt
python -m enki --kayit   # enroll your face (once)
python -m enki           # all senses on; --no-cam --no-mic --no-hub --sessiz
pytest -q
```

<details>
<summary><b>Türkçe dokümantasyon</b></summary>

Nehir'in robotu. Tek bir zihin (hafıza + kişilik + karar) farklı gövdelerden konuşur:
Mac'in terminali, kamera ve mikrofonu, masaüstü yüzü, telefon. İleride oda node'ları (ESP32) da aynı yoldan bağlanacak.

```
pip install -r requirements.txt
python -m enki --kayit        # yüzünü öğret (bir kez)
python -m enki                # her şey açık; --no-cam --no-mic --no-hub --sessiz
pytest -q
```

```
           ┌──────── gövdeler ─────────┐
 terminal ─┤ UserSaid("…", "konsol")   │
 mikrofon ─┤ ear.py: Whisper + "Enki"/bakış/sohbet-devam → UserSaid | Overheard
   kamera ─┤ vision.py: YuNet+SFace → FaceSeen / FaceLeft
  telefon ─┤ hub.py  ws://mac:8765  {"said": …}
           └────────────┬──────────────┘
                        ▼
              brain.py  (tek asyncio kuyruğu, tek tüketici)
                        ▼
              govde.py BodySpeaker ─ Nehir hangi gövdeden konuştuysa cevap oradan çıkar
                        ├─ Mac hoparlörü (EnkiVoice)
                        ├─ telefon: WAV + altyazı
                        └─ gözler (her gövde): {"state": "smug", "text": …}
```

| Modül | Sorumluluk | Ders bağlantısı |
|---|---|---|
| `fsm.py` | DFA: IDLE/LISTENING/THINKING/SPEAKING/SLEEPING, gözler geçişleri dinler | Otomata |
| `memory.py` | SQLite + hashing-trick embedding, cosine recall = `E @ q` | Lineer Cebir |
| `initiative.py` | Non-homogeneous Poisson ile kendiliğinden konuşma | Olasılık |
| `senses/perception/` | YuNet + SFace, sahip galerisi `max(G·e)`, presence DFA (histerezis) | Lineer Cebir, Otomata |
| `senses/ear.py` | VAD segmenter + Whisper, "bana mı konuşuyor" kararı | — |
| `hub.py` | Gövde protokolü, anahtar, HTTP gövde sayfaları | — |
| `govde.py` | Speaker portu: gövdeye yönlendirme, etiket → göz duygusu | — |
| `tts.py` | Ahmet + TON + JARVIS + gerçek gülme kayıtları | Sinyal işleme |

## Gövde protokolü (ws://<mac-ip>:8765)

Gövde → beyin: `{"hello": {"body": "telefon", "caps": ["face","text","speaker"], "key": "…"}}`, sonra
`{"said": "…"}`, `{"overheard": "…"}`, `{"seen": "nehir"}`, `{"left": "nehir"}`.
Beyin → gövde: `{"state": …, "text": …}` (göz), `{"say": …, "audio": <base64 wav>}` (sadece konuşulan gövdeye).
Localhost'tan gelen bağlantı anahtarsız göz ekranıdır (enki-yuz.html, enki_masaustu.py). Ağdan gelen her gövde
`data/govde_anahtari` ile `hello` göndermek zorunda: ortak Wi-Fi ağları herkese açık.

</details>
