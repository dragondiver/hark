# Hark Wake Word

Hark listens for any wake phrase you type in across 8 languages: German, English, Swedish, French, Spanish, Italian, Dutch, and Polish. No recordings, no training, no phoneme dictionary, and no PyTorch. It runs on Pure-ONNX INT8 in about 150 MB of RAM, and v0.6 brings much stronger single-word recognition, zero false alarms over music, and 2x faster Stage 2 verification.

## Before you start

Hark only handles the wake word. Your assistant also needs speech-to-text and text-to-speech, for example the official **Whisper** and **Piper** apps. Install both, start each one on its Info tab, and add them under Settings > Devices & services. Without speech-to-text, Home Assistant quietly refuses to start the assistant and Hark never hears anything.

You also need a device that streams its microphone to Home Assistant, like a Voice PE, ReSpeaker Lite, or Linux satellite.

## Setup

1. On the Configuration tab, remove the default "Hey Jarvis:en" if you don't want it, click **Add** under **Wake phrases**, type plain text like "Elektra", "Hallo Computer", or "Hey Jarvis", and press Enter after each entry. Click the **Save** button directly below **Options**.
2. Switch to the Info tab and click **Start**. The first start downloads about 38 MB of ONNX weights and checks their SHA256 hashes. Afterward, the Log tab lists each compiled phrase and ends with `listening on tcp://0.0.0.0:10400`.
3. Go to Settings > Devices & services and click **Add** on the discovered **Hark Wake Word**. If Discovered is crowded, search for Wyoming.
4. Open Settings > Voice assistants and click your assistant. Make sure faster-whisper and piper are selected, then open the three-dot menu **inside the edit dialog** and choose **Add streaming wake word**. Scroll down, pick hark as the engine and your phrase as the wake word, and click **Update**.
5. Open your satellite under Settings > Devices & services and set its **Assistant** to the one you just configured. Satellites do not follow the preferred assistant automatically.

Now say the wake word, wait for the chime or pause briefly, and say your command. Hark confirms the wake word about 0.15 to 0.25 seconds after you finish it.

## Which devices work with it?

Hark works with any satellite that streams audio to Home Assistant. On a Home Assistant Voice PE or ReSpeaker Lite with Hark firmware, you can pick **Hark Split (ESP32 Stage 1)** to run Stage 1 locally on the ESP32-S3 with zero idle Wi-Fi and automatic Wi-Fi phrase sync, or **In Home Assistant** for continuous streaming. If you use wyoming-satellite on a Raspberry Pi or Linux PC, run it without a local wake word service.

## When something doesn't work

**Nothing in the log when you speak.** As soon as Home Assistant sends audio, the log prints "Audio stream started, listening for: ..." and a periodic "Listening: ..." line with the audio level. If you never see those, check that the assistant has speech-to-text configured and that your satellite uses that assistant.

**The satellite stopped listening.** After Hark restarts or updates, or after a failed command, Home Assistant doesn't always restart Linux wyoming-satellite devices. Reload them under Settings > Devices & services > Wyoming Protocol > three-dot menu > **Reload**. ESPHome satellites live under Settings > Devices & services > ESPHome and reconnect on their own. The FAQ has an automation to reload Linux satellites automatically after every restart.

**A new phrase is missing from the wake word list.** Restart Hark, then reload **Hark Wake Word** under Settings > Devices & services > Wyoming Protocol.

**You want two phrases.** Home Assistant listens for one wake word per assistant. Create a second assistant for a second phrase.

**The first word of your command is cut off.** Pause briefly after the wake word.

**There's no update button.** Restart Home Assistant once, or reload Settings > Devices & services > Home Assistant Supervisor. **Rebuild** does not install a newer version.

**Saving fails with "does not match regular expression".** Check for a stray colon or an unsupported language tag, or just leave the :lang tag off.

**The app stopped.** Check the Log tab, and turn on Watchdog on the Info tab so Home Assistant restarts it automatically.

More answers in the [FAQ](https://github.com/pioborgelt/hark/blob/main/docs/FAQ.md).

## Options

**Wake phrases.** Plain text like "Hallo Computer", "Elektra", or "Hey Jarvis". Optional language tags like :de or :en still work, though Hark doesn't need them. Both multi-word phrases and clear 2 to 3 syllable single words work well in v0.6; avoid tiny one-syllable words like "Ey" or "Yo".

**Sensitivity.** strict gives fewer false triggers, sensitive fewer misses, and balanced sits in between.

**ESP32 model size.** h208 is the 543 KB default with highest accuracy; h144 is 263 KB with half the CPU load for smaller boards. Keep this matching your ESP32 firmware profile.

**CPU threads.** How many threads Hark uses for detection.

**Log near misses.** Logs close candidates that Stage 2 rejected along with their scores. Handy for tuning.

**Save debug clips.** Keeps the last 30 three-second clips in `/data/debug_clips`. This records real audio from your room, so leave it off unless you're debugging.

## Network

Home Assistant talks to the app over its internal network, so no port is opened on your host and it doesn't clash with openWakeWord. Only set a host port under Configuration > Network if something outside Home Assistant needs to reach it.

## Status

This is an alpha. If it misses you or goes off when it shouldn't, please [open an issue](https://github.com/pioborgelt/hark/issues/new) with the phrase, language, sensitivity, your microphone, and the near-miss lines from the log.
