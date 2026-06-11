# TouchDesigner CHOP Execute DAT — Launchpad X → MQTT
#
# Pegar este script en un CHOP Execute DAT que apunte al nodo:
#   midiin_launchpad  (MIDI In CHOP)
#
# Habilitar: onValueChange
#
# El Launchpad X envía valores de 0..127 en Control Change o Note.
# Este script mapea filas de botones a controles de las luces:
#
# FILA SUPERIOR (botones redondos, CC 19-89 en modo Programmer):
#   Botón col 1 (CC 19)  → master brightness  (0.0 a 1.0)
#   Botón col 2 (CC 29)  → pillar speed        (0.0 a 1.0)
#   Botón col 3 (CC 39)  → pillar reaction     (0.0 a 1.0)
#   Botón col 4 (CC 49)  → color mix           (0.0 a 1.0)
#
# FILA 1 de pads (notas 81-88): presets de color
#   Pad 81 → COLOR AUDIO  (paleta original: naranja/verde/azul)
#   Pad 82 → COLOR BRAIN  (paleta orbs: beta/alpha/theta)
#   Pad 83 → COLOR FIRE   (todo rojo-naranja)
#   Pad 84 → COLOR OCEAN  (todo azul-cian)
#   Pad 85 → COLOR VOID   (monocromo blanco frio)
#   Pad 86..88 → libres para asignar
#
# NOTA: Para saber qué CC o nota envía tu Launchpad,
# ve al Textport de TD (Alt+T) y agrega:
#   print(op('midiin_launchpad'))
# y presiona botones. Los valores aparecerán en consola.

MQTT_OP_NAME = 'mqttclient_audio'
# Este DAT debe apuntar al broker LOCAL (192.168.100.225:1883, sin credenciales)
# igual que el script de audio — baja latencia para controles en vivo

TOPICS_MIDI = {
    'master':   '/casa/taller/lights/midi/master',
    'speed':    '/casa/taller/lights/midi/speed',
    'reaction': '/casa/taller/lights/midi/reaction',
    'colormix': '/casa/taller/lights/midi/color_mix',
}

# Mapa de canal MIDI (nombre de canal en MIDI In CHOP) → control
# En TD el MIDI In CHOP crea canales con nombres como "ch1cc19" (canal1, CC19)
# o "ch1n81" (canal 1, nota 81). Ajusta según lo que veas en tu MIDI In.

KNOB_MAP = {
    'ch1cc74': 'master',    # knob superior izquierdo del Launchpad X
    'ch1cc71': 'speed',     # segundo knob
    'ch1cc76': 'reaction',  # tercer knob
    'ch1cc77': 'colormix',  # cuarto knob
}

# Notas para presets de color (valor del color_mix que define la mezcla)
NOTE_COLOR_PRESETS = {
    'ch1n81': 0.0,   # COLOR AUDIO original
    'ch1n82': 1.0,   # COLOR BRAIN orbs
    'ch1n83': 0.0,   # FIRE → override con valor bajo de colormix
    'ch1n84': 0.5,   # OCEAN → mezcla media
    'ch1n85': 0.8,   # VOID → mezcla alta
}

RATE_LIMIT_MS = 120
_last_publish_ms = {}
_last_sent_value = {}


def _now_ms():
    return int(absTime.seconds * 1000)


def _mqtt():
    return op(MQTT_OP_NAME)


def _publish(topic, value_str):
    mqtt = _mqtt()
    if mqtt is None:
        return
    mqtt.publish(topic, value_str.encode('utf-8'))


def _publish_throttled(key, topic, value_str):
    now = _now_ms()
    last = _last_publish_ms.get(key, 0)
    if (now - last) < RATE_LIMIT_MS:
        return
    prev = _last_sent_value.get(key)
    if prev == value_str:
        return
    _last_publish_ms[key] = now
    _last_sent_value[key] = value_str
    _publish(topic, value_str)


def onOffToOn(channel, sampleIndex, val, prev):
    # Nota presionada (pad encendido)
    ch_name = channel.name
    if ch_name in NOTE_COLOR_PRESETS:
        mix = NOTE_COLOR_PRESETS[ch_name]
        _publish(TOPICS_MIDI['colormix'], '{:.4f}'.format(mix))
    return


def whileOn(channel, sampleIndex, val, prev):
    return


def onOnToOff(channel, sampleIndex, val, prev):
    return


def whileOff(channel, sampleIndex, val, prev):
    return


def onValueChange(channel, sampleIndex, val, prev):
    ch_name = channel.name

    # Knobs/faders → controles continuos
    if ch_name in KNOB_MAP:
        control = KNOB_MAP[ch_name]
        topic = TOPICS_MIDI[control]
        # MIDI va de 0..127, normalizar a 0..1
        norm = max(0.0, min(1.0, val / 127.0))
        _publish_throttled(ch_name, topic, '{:.4f}'.format(norm))

    return


def onPulse(channel, sampleIndex, val, prev):
    return
