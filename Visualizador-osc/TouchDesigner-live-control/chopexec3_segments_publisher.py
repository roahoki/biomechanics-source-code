"""
CHOP Execute DAT - chopexec3: Segment MQTT publisher
Attach to null_segments_out. Enable only Value Change.
Publishes segment state to ESP32 whenever constant1 changes.
"""

MQTT_OP = 'mqttclient_audio'

TOPIC_BY_CH = {
    'seg_enable': '/casa/taller/lights/segments/enabled',
    'l_start':    '/casa/taller/lights/segments/left/start',
    'l_end':      '/casa/taller/lights/segments/left/end',
    'l_dir':      '/casa/taller/lights/segments/left/dir',
    'l_enable':   '/casa/taller/lights/segments/left/enabled',
    'l_modifier': '/casa/taller/lights/segments/left/modifier',
    'r_start':    '/casa/taller/lights/segments/right/start',
    'r_end':      '/casa/taller/lights/segments/right/end',
    'r_dir':      '/casa/taller/lights/segments/right/dir',
    'r_enable':   '/casa/taller/lights/segments/right/enabled',
    'r_modifier': '/casa/taller/lights/segments/right/modifier',
}


def norm_value(ch, v):
    iv = int(round(v))
    if ch in ('seg_enable', 'l_enable', 'r_enable'):
        return 1 if iv > 0 else 0
    if ch in ('l_dir', 'r_dir'):
        return 1 if iv >= 0 else -1
    if ch in ('l_start', 'l_end', 'r_start', 'r_end'):
        if iv < 0:
            return 0
        if iv > 299:
            return 299
        return iv
    return iv


def publish(topic, value):
    mqtt = op(MQTT_OP)
    if mqtt is None:
        debug('MQTT DAT no encontrado:', MQTT_OP)
        return
    payload = str(value)
    try:
        mqtt.publish(topic, payload.encode('utf-8'))
    except Exception:
        mqtt.publish(topic, payload)


def onValueChange(channel, sampleIndex, val, prev):
    ch = channel.name
    if ch not in TOPIC_BY_CH:
        return

    new_v = norm_value(ch, val)
    old_v = norm_value(ch, prev)
    if new_v == old_v:
        return

    topic = TOPIC_BY_CH[ch]
    publish(topic, new_v)
    debug('SEG MQTT ->', ch, new_v, topic)
    return
