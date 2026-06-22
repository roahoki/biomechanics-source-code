# TouchDesigner CHOP Execute DAT — Komplete Kontrol MK32 → audio sensitivity
#
# Pegar este script en un CHOP Execute DAT que apunte al nodo:
#   midiin_komplete  (MIDI In CHOP)
#
# Objetivo:
# - Controlar sensibilidad de low / mid / high con 3 perillas.
# - Escribir los valores en un Constant CHOP llamado:
#   midi_audio_sensitivity
# - Ese Constant CHOP debe tener 3 canales nombrados:
#   low_sens, mid_sens, high_sens
#
# Uso recomendado:
# 1) Crea un MIDI In CHOP para el Komplete Kontrol.
# 2) Gira cada perilla y observa en Textport los nombres reales de canal.
#    Ejemplo: ch1cc14, ch1cc15, ch1cc16.
# 3) Ajusta KNOB_MAP si tu teclado usa otros CC.
# 4) Conecta estos canales a los parámetros del análisis audio.

CONTROL_OP_NAME = 'midi_audio_sensitivity'
MQTT_OP_NAME = 'mqttclient_audio'

TOPICS_COLOR = {
    'hue': '/casa/taller/lights/color/hue',
    'sat': '/casa/taller/lights/color/sat',
    'val': '/casa/taller/lights/color/val',
}

# Ajusta estos nombres a lo que realmente entregue tu Komplete Kontrol.
# La forma más común es ch1ccXX (CC MIDI).
KNOB_MAP = {
    'ch1cc14': 'low_sens',
    'ch1cc15': 'mid_sens',
    'ch1cc16': 'high_sens',
}

COLOR_KNOB_MAP = {
    'ch1cc17': 'hue',
    'ch1cc18': 'sat',
    'ch1cc19': 'val',
}

DEFAULT_VALUES = {
    'low_sens': 0.50,
    'mid_sens': 0.50,
    'high_sens': 0.50,
}

RATE_LIMIT_MS = 20
_last_publish_ms = {}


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


def _control_op():
    return op(CONTROL_OP_NAME)


def _mqtt_op():
    return op(MQTT_OP_NAME)


def _set_channel_value(channel_name, value):
    ctrl = _control_op()
    if ctrl is None:
        return

    channel_names = ['low_sens', 'mid_sens', 'high_sens']
    if channel_name not in channel_names:
        return

    index = channel_names.index(channel_name)
    parameter = getattr(ctrl.par, f'value{index}', None)
    if parameter is not None:
        parameter.val = _clamp01(value)


def _seed_defaults():
    ctrl = _control_op()
    if ctrl is None:
        return

    for channel_name, default_value in DEFAULT_VALUES.items():
        _set_channel_value(channel_name, default_value)


def _publish_color(name, value):
    mqtt = _mqtt_op()
    if mqtt is None:
        return
    topic = TOPICS_COLOR.get(name)
    if topic is None:
        return
    mqtt.publish(topic, '{:.4f}'.format(_clamp01(value)).encode('utf-8'))


def onOffToOn(channel, sampleIndex, val, prev):
    return


def whileOn(channel, sampleIndex, val, prev):
    return


def onOnToOff(channel, sampleIndex, val, prev):
    return


def whileOff(channel, sampleIndex, val, prev):
    return


def onValueChange(channel, sampleIndex, val, prev):
    ch_name = channel.name
    now = _now_ms()
    last = _last_publish_ms.get(ch_name, 0)
    if (now - last) < RATE_LIMIT_MS:
        return

    _last_publish_ms[ch_name] = now
    normalized = _clamp01(val / 127.0)

    if ch_name in KNOB_MAP:
        control_name = KNOB_MAP[ch_name]
        _set_channel_value(control_name, normalized)
        return

    if ch_name in COLOR_KNOB_MAP:
        color_name = COLOR_KNOB_MAP[ch_name]
        _publish_color(color_name, normalized)
    return


def onPulse(channel, sampleIndex, val, prev):
    return


_seed_defaults()