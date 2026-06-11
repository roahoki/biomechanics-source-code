
# TouchDesigner CHOP Execute DAT callbacks
# Purpose: publish analyzed audio features to MQTT topics used by ESP32 pillars.
#
# Usage:
# 1) In TouchDesigner, create an Audio Device In CHOP and your analysis chain
#    that outputs channels named: rms, low, mid, high, onset.
# 2) Add a CHOP Execute DAT and point "CHOP" to your final feature CHOP.
# 3) Paste this script into the CHOP Execute DAT.
# 4) Ensure there is an MQTT Client DAT named: mqttclient_audio
#    pointing to your LOCAL broker (192.168.100.225, port 1883, no credentials)
#    NOT to Shiftr.io — local broker = ~10ms latency vs ~150ms cloud
# 5) Enable: onValueChange (others can remain off)

TOPICS = {
    'rms': '/casa/taller/audio/rms',
    'low': '/casa/taller/audio/low',
    'mid': '/casa/taller/audio/mid',
    'high': '/casa/taller/audio/high',
    'onset': '/casa/taller/audio/onset',
}

# Rate limits in milliseconds per channel to reduce MQTT quota usage.
# At these settings, total publish rate is typically <= 20 msg/s while still responsive.
RATE_LIMIT_MS = {
    'rms': 120,
    'low': 30,
    'mid': 250,
    'high': 300,
    'onset': 120,
}

# Ignore tiny changes to avoid flooding with nearly identical values.
DEADBAND = {
    'rms': 0.030,
    'low': 0.006,
    'mid': 0.040,
    'high': 0.040,
    'onset': 0.080,
}

# Floor small background noise to zero so pillars don't stay always lit.
NOISE_FLOOR = {
    'rms': 0.035,
    'low': 0.015,
    'mid': 0.060,
    'high': 0.070,
    'onset': 0.000,
}

_last_publish_ms = {
    'rms': 0,
    'low': 0,
    'mid': 0,
    'high': 0,
    'onset': 0,
}
_last_sent_value = {
    'rms': -1.0,
    'low': -1.0,
    'mid': -1.0,
    'high': -1.0,
    'onset': -1.0,
}


def _now_ms():
    return int(absTime.seconds * 1000)


def _clamp01(v):
    try:
        x = float(v)
    except Exception:
        return 0.0
    if x < 0.0:
        return 0.0
    if x > 1.0:
        return 1.0
    return x


def _publish_feature(name, value):
    mqtt = op('mqttclient_audio')
    if mqtt is None:
        return

    now = _now_ms()
    last = _last_publish_ms.get(name, 0)
    channel_rate_limit = RATE_LIMIT_MS.get(name, 150)
    if (now - last) < channel_rate_limit:
        return

    v = _clamp01(value)
    if v < NOISE_FLOOR.get(name, 0.0):
        v = 0.0

    prev_v = _last_sent_value.get(name, -1.0)
    if prev_v >= 0.0 and abs(v - prev_v) < DEADBAND.get(name, 0.03):
        return

    _last_publish_ms[name] = now
    _last_sent_value[name] = v
    topic = TOPICS[name]
    payload = '{:.3f}'.format(v).encode('utf-8')
    mqtt.publish(topic, payload)


def onOffToOn(channel, sampleIndex, val, prev):
    return


def whileOn(channel, sampleIndex, val, prev):
    return


def onOnToOff(channel, sampleIndex, val, prev):
    return


def whileOff(channel, sampleIndex, val, prev):
    return


def onValueChange(channel, sampleIndex, val, prev):
    name = channel.name
    if name in TOPICS:
        _publish_feature(name, val)
    return


def onPulse(channel, sampleIndex, val, prev):
    return
