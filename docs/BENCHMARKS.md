# Wake-Word Benchmark Results (Hark v0.6)

Every Hark number below uses plain text enrollment with zero audio samples of the target wake word and uninterrupted continuous streaming (the state is never reset between clips).

For v0.6, Hark runs a 100% open-license (**Apache-2.0**), Zero-PyTorch Pure-ONNX INT8 two-stage cascade with **zero post-hoc heuristics**: the bit-exact 543 KB INT8 ESP32-S3 Stage 1 encoder (`h208`, plus a 263 KB `h144` compact profile, identical to `firmware-hark5`), paired with a 2x faster **26.6 MB** weight-quantized INT8 Whisper-base Stage 2 verifier (**27.7 ms median / 39.3 ms p95** on 2 CPU threads, `30.1 MB` total with text encoder) and the new vowel-free, compound-contrastive v0.6 foil generator across 8 languages.

---

## 1. Picovoice 24-Hour Wake-Word Benchmark (10 dB DEMAND Noise)

Evaluated across all 6 official benchmark wake words (`alexa`, `computer`, `jarvis`, `smart mirror`, `snowboy`, `view glass`), ~24.8 hours of continuous background speech mixed with 17 DEMAND noise environments at 10 dB SNR per word (~149 hours total), at the official ceiling of <= 0.1 FA/hour (<= 2.4 FA/24h).

![24h Wake-Word Benchmark at 10 dB Noise](charts/wwb_10db_pareto_v6.png)

| Engine | Enrollment / Type | Languages | Hit Rate @ 10 dB (<= 0.1 FA/h) | Miss Rate |
|---|---|---|---:|---:|
| **Hark v0.6 (280 ms)** | **Zero-Shot Text (Pure-ONNX INT8 · 27.7 ms · 100% Open)** | **8 languages** | **98.05%** *(97.53% @ 0.05 FA/h · 95.36% @ 0.0 FA/h)* | **1.95%** |
| **Hark v0.6 (80 ms real-time)** | **Zero-Shot Text (Low-Latency Default · Pure-ONNX INT8)** | **8 languages** | **97.47%** | **2.53%** |
| Picovoice Porcupine v4 | Closed-Source Fixed Per-Word Models | Proprietary | 97.30% *(published)* | 2.70% |
| Hark v0.5 (280 ms) | Zero-Shot Text (Pure-ONNX INT8 · 56.4 ms) | 8 languages | 94.41% *(93.89% @ 80 ms)* | 5.59% |
| Hark v0.4 | Zero-Shot Text (PyTorch Whisper-Base) | 8 languages | 87.67% | 12.33% |
| Hark v0.3 | Zero-Shot Text (8.7 MB GRU + eSpeak) | EN + DE | 78.14% *(91.01% clean)* | 21.86% |
| Kitt.ai Snowboy | Recorded Audio Templates | Template | 68.10% *(published)* | 31.90% |
| sherpa-onnx 3.3M (Zipformer KWS) | Zero-Shot Text (Open-Source) | EN only | 66.00% | 34.00% |
| CMU PocketSphinx 5.1.1 | Open-Vocab CMUdict (Open-Source) | EN | 48.00% *(published)* | 52.00% |
| Vosk 0.3.45 (small-en-us-0.15) | Open-Vocab ASR Grammar | EN, DE | 32.69% *(4/6 words exceed FA cap)* | 67.31% |
| openWakeWord 0.6.0 | Fixed Pre-Trained Single-Word ONNX | Fixed EN | alexa 87.9%, jarvis 63.3%, computer 0.0% | *(3/6 unavailable)* |
| microWakeWord 2.5.0 | Fixed Pre-Trained Single-Word TFLite | Fixed EN | alexa 89.5% | *(5/6 unavailable)* |

With a **single global threshold across all 6 words** (zero per-word tuning), Hark v0.6 hits **95.36%** at `0.087 FA/h` (`280 ms`) and **94.20%** at `0.094 FA/h` (`80 ms`; `91.40%` at `0.034 FA/h` under the `strict` preset `-0.30 / 0.50 / 2.75`).

### Per-Keyword Hit Rates at 10 dB SNR (<= 0.1 FA/hour)

![Per-Keyword Hit Rate in 10 dB Noise](charts/wwb_words_10db_v6.png)

| Keyword | **Hark v0.6 (280 ms)** | **Hark v0.6 (80 ms)** | **Hark v0.6 (0.0 FA/h)** | Hark v0.5 (280 ms) | Hark v0.4 (10 dB) | sherpa-onnx 3.3M |
|---|---:|---:|---:|---:|---:|---:|
| snowboy | **98.8%** | **98.8%** | **98.3%** | 95.3% | 96.8% | 69.3% |
| computer | **98.5%** | **98.1%** | **92.7%** | 89.8% | 83.0% | 63.3% |
| alexa | **98.1%** | **95.6%** | **97.5%** | 92.4% | 84.1% | 82.9% |
| view glass | **98.0%** | **97.7%** | **98.0%** | 99.3% | 95.0% | 57.1% |
| jarvis | **97.7%** | **96.9%** | **96.6%** | 90.9% | 81.0% | 57.6% |
| smart mirror | **97.3%** | **97.8%** | **89.2%** | 98.9% | 86.2% | 66.1% |
| **6-Word Mean** | **98.05%** | **97.47%** | **95.36%** | 94.41% | 87.67% | 66.00% |

---

## 2. Everyday-Gate v2 (Single Words, Loud Music, "Nur Okay" & Compounds)

Tested on the exact production Pure-ONNX INT8 runtime at **80 ms real-time streaming** with a single global preset (no per-word tuning):
- **Suite 1 ("Nur Okay"):** 112 clips of isolated "okay", "hey", "hallo", "okay mach mal" tested against 5 multi-word targets (`Okay Haus`, `Okay PAI`, `Okay Nabu`, `Hey Mycroft`, `Hey Elektra`).
- **Suite 2 (Single Words & Compounds):** DE + EN single words (`Alexa`, `Computer`, `Jarvis`, `Elektra`, `Aurora`, `Stopp`) across Clean, 3 m Reverb, +5 dB and 0 dB Music, plus 56 hard compound traps (*Elektriker*, *Elektronik*, *Stoppuhr*, *Alexander*, *Computertastatur*).
- **Suite 3 (8.50 query-hours continuous negatives across 8 targets):** Full-range room music (4.23 qh), Rap/Vocals (1.60 qh), and human speech (2.67 qh).
- **Suite 4 (PAI Everyday):** German & English Clean, Quiet `-40 dB`, `+10 dB` Music, and `0 dB` Music.

![Hark v0.6 Everyday-Gate v2](charts/everyday_gate_v6.png)

| Suite / Metric (Global `balanced` Preset, 80 ms) | Hark v0.5 (`h208`) | **Hark v0.6 (`h208`, `1.75`/`2.00`)** | Hark v0.5 (`h144`) | **Hark v0.6 (`h144`, `bal` / `strict`)** |
|---|---:|---:|---:|---:|
| **Suite 1: "Nur Okay" Partial FA (112 clips)** | 50 FA | **1 FA** *(0 on PAI/Nabu/Mycroft/Elektra)* | 58 FA | **1 FA** / **0 FA** (`strict`) |
| **Suite 2: Single Words 4-Cond Mean (DE+EN)** | 73.4% | **88.3%** (`1.75`) / **87.0%** (`2.00`) | 66.2% | **87.3%** (`+21.1 pp`) |
| — Clean / 3 m Reverb | 85.0% / 76.9% | **95.6% / 91.2%** (`EN clean: 99.2%`) | 85.6% / 67.5% | **96.2% / 91.2%** |
| — +5 dB Music / **0 dB Music** | 70.0% / 61.9% | **86.9% / 79.4%** (`1.50: 80.0%`) | 63.1% / 48.8% | **83.8% / 78.1%** (`+29.3 pp`) |
| **Suite 2: Compound Traps FA (56 clips)** | 62.5% | **21.4%** *(Elektra **0/20**, Stopp **0/12**)* | 48.2% | **12.5%** *(Elektra **0/20**, Stopp **0/12**)* |
| **Suite 3: Full-Range Music (4.23 qh)** | 1 FA (`0.236/h`) | **0 FA (`0.000 FA/h`)** | 0 FA | **0 FA (`0.000 FA/h`)** |
| **Suite 3: Rap & Vocals (1.60 qh)** | 0 FA | **0 FA (`0.000 FA/h`)** | 0 FA | **0 FA (`0.000 FA/h`)** |
| **Suite 3: Overall (8.50 qh, 8 targets)** | `0.235 FA/h` (2 FA) | **`0.118 FA/h` (1 FA)** | `0.118 FA/h` | **`0.118 FA/h` (1 FA)** |
| **Suite 4: PAI Clean / Quiet `-40 dB` / +10 / 0 dB** | 98.3 / 98.3 / 95.0 / 89.2% | **97.5 / 97.5 / 95.0 / 84.2%** | 98.3 / 96.7 / 93.3 / 88.3% | **98.3 / 95.8 / 95.8 / 86.7%** |

---

## 3. OpenVoiceOS Streaming Benchmark (Home Assistant Wake Words)

Evaluated on OpenVoiceOS/ww-stream-bench: 10 hours of continuous negative English audio and 400 triggers per wake phrase.

![OpenVoiceOS Streaming Benchmark](charts/ovos_ohf_bench_v6.png)

| Engine | Type | Okay Nabu (<= 0.1 FA/h) | Hey Mycroft (<= 0.1 FA/h) | Hey Jarvis (<= 0.1 FA/h) | **3-Word Mean** |
|---|---|---:|---:|---:|---:|
| **Hark v0.6 (h208, 280 ms)** | Zero-shot text (ONNX INT8 · 27.7 ms) | **98.3%** | **92.3%** | **96.3%** | **95.6%** *(95.3% @ 80 ms · 94.2% @ 0.0 FA/h)* |
| **Hark v0.6 (h144, 263 KB)** | Zero-shot text (compact ESP32 profile) | **98.5%** | **91.5%** | **95.3%** | **95.1%** *(94.5% @ 80 ms)* |
| Hark v0.5 (h208, 80 ms) | Zero-shot text (ONNX INT8 · 56.4 ms) | 98.5% *(96.8% @ 280 ms)* | 98.8% | 98.3% | 98.5% *(had 50 FA on "Nur Okay")* |
| Hark v0.4 | Zero-shot text (8 languages) | 82.5% | 83.5% | 77.5% | 81.2% |
| OHF microWakeWord + Parakeet 110M | Pre-trained fixed word | 62.3% | 68.3% | 90.3% | 73.6% |
| microWakeWord v2 standalone | Pre-trained fixed word | 54.8% | 43.0% | 90.0% | 62.6% |

*(Transparent tradeoff: Hark v0.5 scored higher on `Hey Mycroft` in OVOS because it accepted isolated prefix words far more loosely, which caused 50 false alarms on "Nur Okay". Hark v0.6 beats OHF on every phrase by +22 pp on average and beats v0.5 on `Okay Nabu` at 280 ms while slashing partial-phrase false triggers by 98%.)*

---

## 4. 8-Language Zero-Shot Recall & Held-Out Reels Hard Negatives

Evaluated on real human Common Voice 22 speakers across all 8 supported languages against 1.5 hours of disjoint Reels/TikTok hard negatives (at 0.2% Reels FPR; **0.00 FA/h** at production threshold):

![8-Language Common Voice 22 Recall vs Disjoint Reels](charts/multilang_8_cv22_v6.png)

| Language | **Hark v0.6 (std)** | **Hark v0.6 (80 ms ShortLA)** | **Hark v0.6 (quiet -38 dB)** | Hark v0.5 (std) | Hark v0.4 (std) |
|---|---:|---:|---:|---:|---:|
| Swedish (sv) | **100.0%** | **100.0%** | **94.5%** | 98.2% | 100.0% |
| Italian (it) | **98.6%** | **97.1%** | **92.9%** | 98.6% | 88.6% |
| German (de) | **97.1%** | **97.1%** | **91.4%** | 97.1% | 77.1% |
| Dutch (nl) | **95.7%** | 90.0% | **91.4%** | 95.7% | 95.7% |
| Polish (pl) | **95.7%** | **95.7%** | **88.6%** | 95.7% | 85.7% |
| English (en) | **94.3%** | **95.7%** | **92.9%** | 85.7% | 78.6% |
| Spanish (es) | **94.3%** | 91.4% | **84.3%** | 94.3% | 74.3% |
| French (fr) | **91.4%** | **97.1%** | **84.3%** | 90.0% | 88.6% |
| **8-Language Mean** | **95.89%** | **95.51%** | **90.04%** | 94.41% | 86.07% |
