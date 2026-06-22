"""
CHOP Execute DAT - Audio feature publisher to ESP32 via MQTT

Attach to null_features. Enable only Value Change.
Publishes rms/low/mid/high/onset to the local MQTT broker
so the ESP32 can react to audio in real time.

Expected channels in null_features: rms, low, mid, high, onset
MQTT DAT: mqttclient_audio
"""

MQTT_OP = 'mqttclient_audio'

TOPIC_BY_CH = {
    'rms':   '/casa/taller/audio/rms',
    'low':   '/casa/taller/audio/low',
    'mid':   '/casa/taller/audio/mid',
    'high':  '/casa/taller/audio/high',
    'onset': '/casa/taller/audio/onset',
}


def _publish(topic, value):
    mqtt = op(MQTT_OP)
    if mqtt is None:
        return
    payload = '{:.4f}'.format(float(value))
    try:
        mqtt.publish(topic, payload.encode('utf-8'))
    except Exception:
        mqtt.publish(topic, payload)


def onValueChange(channel, sampleIndex, val, prev):
    topic = TOPIC_BY_CH.get(channel.name)
    if topic is None:
        return
    _publish(topic, val)
    return
