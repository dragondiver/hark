# ESP32 satellites (Voice PE & ReSpeaker Lite)

Stock Voice PE and ReSpeaker Lite firmware only listen for a few fixed on-device wake words. The Hark firmware adds one setting, **Wake word engine location**, with three modes:

- **On device:** behaves identically to the stock firmware.
- **Hark Split (ESP32 Stage 1):** runs Hark's 543 KB INT8 Stage 1 directly on the ESP32-S3 with zero idle Wi-Fi streaming. The `firmware-hark5` binary is bit-identical and drop-in compatible with Hark v0.6. Only when Stage 1 hears a candidate does the satellite burst a 1.6 s PSRAM pre-roll plus your live command to Home Assistant for Stage 2 Whisper verification in about 150 to 250 ms. If Stage 2 rejects it, the satellite cancels silently without flashing LEDs, playing a chime, or ducking music.
- **In Home Assistant:** streams the microphone continuously to Home Assistant so Hark listens on the server. Useful if you switch phrases often or point different satellites at different assistants without syncing a single Stage 1 phrase to the ESP32.

In both Hark modes, music only ducks and the wake chime only plays once Hark confirms the wake word. The center button, mute switch, timers, and "stop" word keep working as usual. The firmware also applies +12 dB microphone gain before 16-bit truncation, enables Home Assistant's 31 dBFS auto-gain, disables Wi-Fi modem sleep for low-latency bursts, keeps HTTP/Sendspin task stacks in PSRAM for internal SRAM headroom, and patches a race condition in ESPHome's `voice_assistant` where a late `RUN_END` from a cancelled run could kill the next one.

Supported boards:
- **Home Assistant Voice PE (16 MB):** based on official `26.11.0`, with on-device Hark Stage 1, wake sound, and auto-gain. 8 MB models aren't built yet. Feedback in [issue #1](https://github.com/pioborgelt/hark/issues/1) helps a lot.
- **ReSpeaker Lite (XIAO ESP32-S3):** based on formatBCE's `2026.11.1`, tested end-to-end on real hardware. Needs a 2.4 GHz U.FL antenna on the XIAO and [XMOS 48 kHz I2S firmware 1.1.0+](https://wiki.seeedstudio.com/xiao_respeaker/#flash-the-i2s-firmware) flashed via the main board USB port. Skip the XMOS step if you already ran formatBCE's firmware.

## Setup

You need a USB-C data cable, Chrome or Edge on a computer, and the Hark app running in Home Assistant. See the [app docs](../hark_addon/DOCS.md) first if you haven't installed Hark yet.

1. **Flash once over USB.** Plug the device into your computer. On ReSpeaker Lite, use the USB-C port on the small XIAO board. Open [pioborgelt.github.io/hark/firmware](https://pioborgelt.github.io/hark/firmware/), pick your device, click **Install Hark firmware**, select **USB JTAG/serial debug unit**, and install. USB flashing wipes Wi-Fi, so enter your Wi-Fi credentials at the end and click **Skip**.
2. **Add to Home Assistant.** Go to Settings > Devices & services, click **Add** on the discovered device, and submit. If your device doesn't show up automatically, click **Add integration > ESPHome > Set up another instance of ESPHome** and enter its IP address with port 6053. Skip any Sendspin multiroom card; in the voice wizard, skip the "Okay Nabu" screen and pick local processing.
3. **Attach Hark.** Open Settings > Voice assistants, click your assistant, open the three-dot menu **inside the edit dialog**, choose **Add streaming wake word**, and pick **hark** plus your phrase.
4. **Pick a mode.** Open Settings > Devices & services > ESPHome > your device. Under **Configuration**, set **Assistant** to your Hark assistant and set **Wake word engine location** to **Hark Split (ESP32 Stage 1)** for 0% idle Wi-Fi, or **In Home Assistant** for continuous streaming. Leave the two stock on-device wake-word dropdowns empty; Hark doesn't use them.
   - Under **Diagnostics**, **Streaming status** shows `Hark Stage 1 local (0% Wi-Fi idle)` in Split mode or `streaming, waiting for wake word` in Streaming mode.
   - In Split mode, the Hark app compiles your primary phrase into a ~1.1 KB `HKWPv5` packet and syncs it to your satellite over Wi-Fi automatically. You can check **Hark Stage 1 phrase** under Diagnostics and **Hark Stage 1 threshold** under Configuration. No reflashing needed when you change your phrase.

Say your wake word, wait for the chime, and give your command.

## Updates and going back

Future Hark builds show up as normal firmware updates in Home Assistant and keep your settings. To go back to stock, flash over USB from the [Voice PE installer](https://esphome.github.io/home-assistant-voice-pe/) or [formatBCE's ReSpeaker Lite installer](https://formatbce.github.io/Respeaker-ESPHome-integration/lite/).

## Troubleshooting

- **Device not listed in Chrome:** Try a different USB cable; many are charge-only. On ReSpeaker Lite, hold **BOOT** on the XIAO while plugging in. On Linux, run `sudo usermod -aG dialout $USER` and log back in.
- **Flash fails halfway:** Reload the page and plug directly into a USB port without a hub.
- **Nothing in the Hark log:** Check that **Wake word engine location** is set to **Hark Split (ESP32 Stage 1)** or **In Home Assistant**, the device's **Assistant** matches your Hark assistant, and that assistant has speech-to-text configured.
- **Stage 1 phrase didn't update in Split mode:** Make sure the Hark app is 0.5.0-alpha or newer; it syncs HKWPv5 packets automatically every 45 seconds. Check **Hark Stage 1 phrase** and **Hark Stage 1 threshold** on the ESPHome device page.
- **Misses or lag in Streaming mode:** Usually Wi-Fi drops. Switch to **Hark Split (ESP32 Stage 1)** so audio only crosses Wi-Fi on a wake word, or check the ReSpeaker U.FL antenna.
- **First word cut off:** Pause briefly after the wake word while Stage 2 confirms it.
- **ReSpeaker mute / user buttons dead:** Bridge the `USR->D2` and `MUTE->D3` solder jumpers on the board.
- **Reflashing over USB or changing Wi-Fi:** USB flashing resets the device, so re-enter Wi-Fi, click **Reconfigure** in Home Assistant, and pick your **Wake word engine location** again.

Technical details and build steps are in [firmware/README.md](../firmware/README.md).
