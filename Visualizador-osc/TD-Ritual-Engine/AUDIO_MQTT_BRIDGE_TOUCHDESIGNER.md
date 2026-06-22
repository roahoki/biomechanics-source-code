# TouchDesigner Audio -> MQTT Bridge (Mixer to ESP32 Lights)

This is the TouchDesigner setup to connect your mixer audio to the ESP32 pillars.

## What this does
- Captures audio from your DJ mixer (USB interface or line in)
- Extracts 5 features: `rms`, `low`, `mid`, `high`, `onset`
- Publishes these features to MQTT topics expected by your ESP32 firmware

Target ESP32 topics:
- `/casa/taller/audio/rms`
- `/casa/taller/audio/low`
- `/casa/taller/audio/mid`
- `/casa/taller/audio/high`
- `/casa/taller/audio/onset`

## Important
TouchDesigner project files (`.toe`) are binary and must be saved from TouchDesigner itself.
From this repo, you get the callback script ready to paste and exact network recipe.

## Build network in TouchDesigner (5-10 min)
1. Add `audioDeviceIn1` (Audio Device In CHOP)
- Device: your mixer audio interface
- Sample Rate: 48000
- Channels: stereo

2. Add `analyze1` (Analyze CHOP)
- Input: `audioDeviceIn1`
- Function: RMS
- Rename output channel to: `rms`

3. Create 3 band split paths (low/mid/high)
- Duplicate input to three Filter CHOPs:
  - `filter_low`: low pass around 180 Hz
  - `filter_mid`: band pass around 250-2500 Hz
  - `filter_high`: high pass around 4000 Hz
- After each filter, add Analyze CHOP (RMS)
- Rename channels to: `low`, `mid`, `high`

4. Add `onset_math1` chain for onset (simple transient detector)
- Start from full-band signal (or summed mono)
- Use a Slope/Derivative style setup (Difference CHOP or Math with frame diff)
- Rectify and scale to 0..1
- Name channel: `onset`

5. Merge features
- Add `merge_features1` (Merge CHOP)
- Channels in one CHOP must be exactly:
  - `rms`, `low`, `mid`, `high`, `onset`

6. Add MQTT client
- Add `mqttclient_audio` (MQTT Client DAT)
- Broker: `192.168.100.225`
- Port: `1883`
- No username, no password
- Connect and verify status is connected

7. Add CHOP Execute DAT
- Add `chop_exec_audio_publish`
- Parameter `CHOP`: `merge_features1`
- Enable `onValueChange`
- Paste file content from:
  - `scripts/td_audio_mqtt_publish_callbacks.py`

8. Optional MIDI controls publishing
- You can publish:
  - `/casa/taller/lights/midi/master`
- For pillar color, use HSV topics from Launchpad:
  - `/casa/taller/lights/color/hue`
  - `/casa/taller/lights/color/sat`
  - `/casa/taller/lights/color/val`

9. Komplete Kontrol sensitivity control (low/mid/high)
- Add another `MIDI In CHOP` for your Komplete Kontrol keyboard.
- Create a `CHOP Execute DAT` pointing to that MIDI In CHOP.
- Add a `Constant CHOP` named `midi_audio_sensitivity` with channels:
  - `low_sens`
  - `mid_sens`
  - `high_sens`
- Paste `scripts/td_komplete_kontrol_sensitivity_callbacks.py` into the CHOP Execute DAT.
- In that script, adjust `KNOB_MAP` to match the actual CC channel names printed by TouchDesigner.
- The audio publish script will read those values and gate the final MQTT output before the ESP32 sees it.

10. Launchpad X 8x8 color grid
- Add another `MIDI In CHOP` for your Launchpad X in programmer mode.
- Create a `CHOP Execute DAT` pointing to it.
- Paste `scripts/td_launchpad_mqtt_callbacks.py` into that DAT.
- The 8x8 pads should map to a hue/saturation/value grid.
- The ESP32 will read those HSV values and render the pillars with that color while audio controls intensity.

## Suggested TD wiring for sensitivity
1. `midiin_komplete` → `chop_exec_komplete_sensitivity`
2. `midi_audio_sensitivity.low_sens` → low band Range/Math threshold
3. `midi_audio_sensitivity.mid_sens` → mid band Range/Math threshold
4. `midi_audio_sensitivity.high_sens` → high band Range/Math threshold

## Suggested TD wiring for color
1. `midiin_launchpad` → `chop_exec_launchpad_color`
2. Launchpad pads publish HSV topics directly to MQTT
3. ESP32 subscribes to `/casa/taller/lights/color/{hue,sat,val}`

## Practical interpretation
- Higher knob value = more sensitivity = easier to trigger.
- Lower knob value = less sensitivity = stricter gate.
- Start from `0.5` on all three knobs and tune live while music is playing.
- Launchpad grid: left/right changes hue, up/down changes saturation/value.

## Validation checklist
1. In ESP32 serial, both pillars react to music dynamics.
2. If you stop TouchDesigner, pillars fade to almost off after ~5s.
3. Kick should grow `low` row, vocals/synth should drive `mid`, hats should drive `high`.
4. On strong transients, you should see brief white flash (onset).

## Quick fallback test (without full analysis)
If you need a smoke test fast, publish static values from Textport:

```python
op('mqttclient_audio').publish('/casa/taller/audio/rms', '0.8')
op('mqttclient_audio').publish('/casa/taller/audio/low', '1.0')
op('mqttclient_audio').publish('/casa/taller/audio/mid', '0.3')
op('mqttclient_audio').publish('/casa/taller/audio/high', '0.1')
op('mqttclient_audio').publish('/casa/taller/audio/onset', '1.0')
```

You should immediately see pillars respond.

## Save your project file
After wiring this network in TD:
- File -> Save As -> `biomechanics_audio_to_lights_v1.toe`

This `.toe` is your final TouchDesigner file for live use.
