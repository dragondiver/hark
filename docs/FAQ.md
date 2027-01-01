# Hark FAQ

Common setup hiccups and questions, verified on Home Assistant 2026.12.

- [Setup](#setup)
- [It doesn't hear me](#it-doesnt-hear-me)
- [It hears too much](#it-hears-too-much)
- [Phrases](#phrases)
- [Updates](#updates)
- [Devices and satellites](#devices-and-satellites)
- [Docker](#docker)
- [Privacy and resources](#privacy-and-resources)

## Setup

### There is no "Add-ons" menu. Where do I install it?

Home Assistant renamed add-ons to **Apps**. Go to Settings > Apps > **Install app** > three-dot menu > **Repositories** > **Add**, paste `https://github.com/pioborgelt/hark`, and click **Add** again.

Search for **Hark Wake Word**, install it, save your phrases on the Configuration tab, and click **Start** on the Info tab. New apps start out stopped.

### It's installed and running. Now what?

Hark only handles the wake word. Home Assistant still needs speech-to-text, text-to-speech, and the wiring between them:

1. Install the official **Whisper** and **Piper** apps, start both, and add them under Settings > Devices & services. Without speech-to-text, Home Assistant quietly refuses to run the assistant and Hark never gets audio.
2. Add **Hark Wake Word** under Settings > Devices & services. If the Discovered list is crowded, search for Wyoming.
3. Open Settings > Voice assistants, click your assistant, and select faster-whisper and piper. Then open the three-dot menu **inside that dialog**, click **Add streaming wake word**, pick hark and your phrase, and click **Update**.

### Do I have to remove openWakeWord first?

No, both can run side by side. Each assistant picks one of them.

## It doesn't hear me

Open the Hark app and check the **Log** tab:

- **Nothing after "listening on tcp://..."**: Home Assistant isn't sending audio to Hark. See below.
- **"Audio stream started, listening for: ..."**: Audio arrives and Hark is listening for that phrase. If it's the wrong one, see [It listens for the wrong phrase](#it-listens-for-the-wrong-phrase).
- **"peak level -60 dBFS" or "nearly silent"**: The microphone is muted or way too quiet. Check the mute switch on your satellite.
- **"Near-miss rejected by Stage-2 ... combined=1.42 < 1.75"**: Close call. Try sensitive, speak clearly, or pick a slightly longer phrase.
- **"DETECTED: ..." but nothing happens**: Hark triggered fine and something later in the pipeline failed, usually speech-to-text.

### The log never says "Audio stream started"

The usual causes, most likely first:

1. The assistant has no speech-to-text configured. Home Assistant silently skips wake-word detection without showing an error.
2. Your satellite is assigned to a different assistant. Open the satellite under Settings > Devices & services and check its Assistant setting; satellites do not automatically follow the preferred assistant.
3. A Linux satellite stopped listening after a reboot, update, or failed command. See the next question.

### My Linux satellite stops listening after a reboot, update, or failed command

With wyoming-satellite on Linux or Raspberry Pi, Home Assistant stops streaming after a failed run or whenever Hark restarts, and doesn't resume until you reload the satellite under Settings > Devices & services > Wyoming Protocol > three-dot menu > **Reload**.

You can automate that after restarts:

```yaml
alias: Reload voice satellites after start
triggers:
  - trigger: homeassistant
    event: start
actions:
  - delay:
      seconds: 90   # give Whisper, Piper and Hark time to start
  - action: homeassistant.reload_config_entry
    target:
      entity_id: assist_satellite.living_room   # your satellite
mode: single
```

ESPHome satellites like Voice PE and ReSpeaker Lite reconnect on their own.

### The first word of my command is missing

Hark confirms the wake word about 0.15 to 0.25 seconds after you finish saying it, so Stage 2 can check the trailing audio against look-alikes. Pause briefly after the wake word, or wait for the chime, before speaking your command.

### It listens for the wrong phrase

Home Assistant uses one wake word per assistant and defaults to the first phrase in the list. Pick your phrase in the assistant and make sure your satellite uses that assistant.

## It hears too much

### It goes off during normal conversation

Switch sensitivity to strict, and pick a 2 to 4 syllable phrase nobody says in passing, like "Elektra", "Hallo Kühlschrank", or "Hey Jarvis". Turning on **Log near misses** shows how close each trigger was.

### What do strict, balanced and sensitive actually do?

They set the combined Stage 1 + Stage 2 threshold: 2.50 for strict, 1.75 for balanced, and 1.00 for sensitive in v0.6. Short phrases up to 7 characters automatically get an extra +0.25 margin. Near-miss log lines print your score right next to the threshold, like `combined=1.42 < 1.75`.

## Phrases

### How do I write a phrase?

Just type plain text, like "Elektra", "Hallo Kühlschrank", or "Hey Jarvis". Optional language tags like :de or :en still work, though Hark doesn't need them.

### Saving fails with "does not match regular expression"

Check for a stray colon or an unsupported language tag. When in doubt, leave the tag off.

### Which phrases work best?

Both multi-word phrases like "Hallo Kühlschrank" or "Hey Jarvis" and clear 2 to 3 syllable single words like "Elektra", "Computer", "Alexa", or "Jarvis" work well in v0.6. Avoid tiny one-syllable words like "Ey" or "Yo", and words you say constantly in normal conversation.

### Which languages and characters are supported?

8 languages: German, English, Swedish, French, Spanish, Italian, Dutch, and Polish. Umlauts, ß, accents, and made-up names work fine. Non-Latin scripts and emoji aren't supported yet.

### I added a phrase, but it's not in the assistant's list

Restart the Hark app after saving, then reload **Hark Wake Word** under Settings > Devices & services > Wyoming Protocol.

## Updates

### It says "Update available", but there's no update button

Right after the first install, the update button is sometimes missing until you restart Home Assistant or reload the **Home Assistant Supervisor** integration. **Rebuild** does not install a newer version.

### Nothing reacts after an update

Linux wyoming-satellite devices go quiet when Hark restarts. Reload them under Wyoming Protocol, as described [above](#my-linux-satellite-stops-listening-after-a-reboot-update-or-failed-command).

## Devices and satellites

### Does Hark run on my ESP32, Voice PE, or ReSpeaker Lite?

Yes. With the Hark firmware from the [ESP32 satellite guide](ESP32_SATELLITE.md), choose **Hark Split (ESP32 Stage 1)** and the 543 KB INT8 first stage runs directly on the ESP32-S3 with 0% idle Wi-Fi streaming. The Home Assistant app syncs your wake phrase over Wi-Fi automatically, and Stage 2 only runs on Home Assistant when Stage 1 hears a candidate. You can also choose **In Home Assistant** for continuous streaming.

For wyoming-satellite on a Raspberry Pi or Linux PC, run it without a local wake word service.

### Can I use several phrases at once?

Hark can listen for multiple phrases, while Home Assistant assigns one wake word per assistant. Create a second assistant if you want a second phrase.

## Docker

### What host and port do I enter in the Wyoming dialog?

Enter your Docker host's LAN IP and port 10400. The dialog defaults to port 0, so make sure to change it. `localhost` only works if Home Assistant itself runs in Docker with `network_mode: host` on the same machine.

### The container runs, but Home Assistant can't connect

Check `docker logs wyoming-hark` and wait for `listening on tcp://0.0.0.0:10400`. The first start downloads about 40 MB of ONNX weights before opening the port. Also verify `-p 10400:10400` is published and open in your firewall.

### Where are weights, debug clips and settings stored?

Inside the `/data` volume: `models/` holds the weights with SHA256 verification on every start, and `debug_clips/` is used if `HARK_DEBUG_CLIP_DIR` is set.

### How do I change the phrases?

Update `HARK_PHRASES` separated by `;`, recreate the container, and reload Hark under Settings > Devices & services > Wyoming Protocol.

## Privacy and resources

### Does Hark record or upload anything?

No, everything runs locally on your machine. Nothing is saved unless you enable **Save debug clips**, which keeps the last 30 three-second clips in `/data/debug_clips`. In **Hark Split** mode, audio only crosses Wi-Fi when Stage 1 hears a candidate.

### How much CPU, RAM and install time does it need?

Around 150 MB of RAM and minimal idle CPU on Pure-ONNX INT8 with zero PyTorch. The pre-built image is about 300 MB and downloads about 40 MB of ONNX weights on first start.
