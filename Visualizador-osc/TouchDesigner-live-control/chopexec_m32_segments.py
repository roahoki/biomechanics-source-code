"""
CHOP Execute DAT - Komplete Kontrol M32 control (no mouse)

Attach this DAT to your M32 MIDI CHOP and enable only Value Change.
This script controls global audio/midi light parameters and segment bounds.
"""

import re

# -----------------------------
# USER CONFIG
# -----------------------------
STATE_CHOP_PATH = 'constant1'      # CHOP with channels: seg_enable,l_start,l_end,l_dir,l_enable,r_start,r_end,r_dir,r_enable
MQTT_DAT_PATH = 'mqttclient_audio' # MQTT Client DAT used for publish(topic, payload)
PROJECT_PATH = '/project1'         # Shared storage with Launchpad DAT

LED_MIN = 0
LED_MAX = 299
MIN_SEGMENT_SIZE = 2

# Expected CC numbers for Komplete Kontrol M32 knobs.
# If your CHOP uses different CC IDs, change these values.
CC_MAP = {
    14: 'k1_master',
    15: 'k2_reaction',
    16: 'k3_speed',
    17: 'k4_hue',
    18: 'k5_sat',
    19: 'k6_val',
    20: 'k7_start',
    21: 'k8_end',
    28: 'k_other_start',
    29: 'k_other_end',
}

# Note mappings (C1..E2 style). Change if your note numbers differ.
NOTE_MAP = {
    41: ('select_target', 'left'),    # C
    43: ('select_target', 'right'),   # D
    45: ('toggle_edit_both', None),   # E
    46: ('toggle_dir', None),         # F
    48: ('toggle_target_enable', None), # G
    50: ('toggle_seg_enable', None),  # A
    52: ('fx', 'center_blast'),       # B
    53: ('fx', 'spot_left'),          # C+1
    55: ('fx', 'spot_right'),         # D+1
    57: ('fx', 'spot_both'),          # E+1
}

TOPIC_MIDI = {
    'k1_master': '/casa/taller/lights/midi/master',
    'k2_reaction': '/casa/taller/lights/midi/reaction',
    'k3_speed': '/casa/taller/lights/midi/speed',
    'k4_hue': '/casa/taller/lights/color/hue',
    'k5_sat': '/casa/taller/lights/color/sat',
    'k6_val': '/casa/taller/lights/color/val',
}

FX_TOPICS = {
    'center_blast': '/casa/taller/lights/fx/center_blast',
    'spot_left': '/casa/taller/lights/fx/spot_left',
    'spot_right': '/casa/taller/lights/fx/spot_right',
    'spot_both': '/casa/taller/lights/fx/spot_both',
}

# -----------------------------
# INTERNAL HELPERS
# -----------------------------
def _project():
    p = op(PROJECT_PATH)
    if p is None:
        p = parent()
    return p


def _state():
    c = op(STATE_CHOP_PATH)
    if c is None:
        raise RuntimeError('STATE CHOP not found: {}'.format(STATE_CHOP_PATH))
    return c


def _mqtt():
    return op(MQTT_DAT_PATH)


def _parse_int_from_name(name):
    m = re.findall(r'\d+', str(name))
    if not m:
        return None
    return int(m[-1])


def _is_cc_channel(name):
    n = str(name).lower()
    return ('cc' in n) or ('control' in n) or ('ctrl' in n)


def _is_note_on(val, prev):
    return float(val) > 0.0 and float(prev) <= 0.0


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _to_int(v):
    try:
        return int(round(float(v)))
    except Exception:
        return 0


def _to_float_01(v):
    f = float(v)
    if f > 1.0:
        f = f / 127.0
    return _clamp(f, 0.0, 1.0)


def _scale_01_to_led(v01):
    return int(round(LED_MIN + v01 * (LED_MAX - LED_MIN)))


def _publish(topic, value):
    m = _mqtt()
    if m is None:
        return
    payload = str(value)
    try:
        m.publish(topic, payload.encode('utf-8'))
    except Exception:
        m.publish(topic, payload)


def _get_ch(ch_name, fallback=0):
    c = _state()
    ch = c[ch_name]
    if ch is not None:
        return _to_int(ch.eval())

    # Fallback for Constant CHOP layouts using nameN/valueN pairs.
    for i in range(0, 64):
        pn = getattr(c.par, 'name{}'.format(i), None)
        pv = getattr(c.par, 'value{}'.format(i), None)
        if pn is None or pv is None:
            continue
        if str(pn.eval()) == ch_name:
            return _to_int(pv.eval())
    return fallback


def _set_ch(ch_name, value):
    c = _state()
    p = getattr(c.par, 'value' + ch_name, None)
    if p is not None:
        p.val = value
        return

    # Fallback for Constant CHOP layouts using nameN/valueN pairs.
    for i in range(0, 64):
        pn = getattr(c.par, 'name{}'.format(i), None)
        pv = getattr(c.par, 'value{}'.format(i), None)
        if pn is None or pv is None:
            continue
        if str(pn.eval()) == ch_name:
            pv.val = value
            return


def _get_store(key, default):
    p = _project()
    if p.fetch(key, None) is None:
        p.store(key, default)
    return p.fetch(key)


def _set_store(key, value):
    _project().store(key, value)


def _selected_target():
    return _get_store('segment_selected_target', 'left')


def _edit_both():
    return bool(_get_store('segment_edit_both', False))


def _targets():
    if _edit_both():
        return ['left', 'right']
    return [_selected_target()]


def _validate_segment(prefix):
    s = _get_ch(prefix + '_start')
    e = _get_ch(prefix + '_end')

    s = _clamp(s, LED_MIN, LED_MAX)
    e = _clamp(e, LED_MIN, LED_MAX)

    if e - s < (MIN_SEGMENT_SIZE - 1):
        e = _clamp(s + (MIN_SEGMENT_SIZE - 1), LED_MIN, LED_MAX)
        s = _clamp(e - (MIN_SEGMENT_SIZE - 1), LED_MIN, LED_MAX)

    _set_ch(prefix + '_start', s)
    _set_ch(prefix + '_end', e)


def _set_start_for_targets(v01):
    led = _scale_01_to_led(v01)
    for t in _targets():
        p = 'l' if t == 'left' else 'r'
        end_val = _get_ch(p + '_end')
        led_safe = min(led, end_val - (MIN_SEGMENT_SIZE - 1))
        _set_ch(p + '_start', _clamp(led_safe, LED_MIN, LED_MAX))
        _validate_segment(p)


def _set_end_for_targets(v01):
    led = _scale_01_to_led(v01)
    for t in _targets():
        p = 'l' if t == 'left' else 'r'
        start_val = _get_ch(p + '_start')
        led_safe = max(led, start_val + (MIN_SEGMENT_SIZE - 1))
        _set_ch(p + '_end', _clamp(led_safe, LED_MIN, LED_MAX))
        _validate_segment(p)


def _other_prefix():
    return 'r' if _selected_target() == 'left' else 'l'


def _set_start_for_other(v01):
    led = _scale_01_to_led(v01)
    p = _other_prefix()
    end_val = _get_ch(p + '_end')
    led_safe = min(led, end_val - (MIN_SEGMENT_SIZE - 1))
    _set_ch(p + '_start', _clamp(led_safe, LED_MIN, LED_MAX))
    _validate_segment(p)


def _set_end_for_other(v01):
    led = _scale_01_to_led(v01)
    p = _other_prefix()
    start_val = _get_ch(p + '_start')
    led_safe = max(led, start_val + (MIN_SEGMENT_SIZE - 1))
    _set_ch(p + '_end', _clamp(led_safe, LED_MIN, LED_MAX))
    _validate_segment(p)


def _toggle_dir(prefix):
    d = _get_ch(prefix + '_dir', 1)
    _set_ch(prefix + '_dir', -1 if d >= 0 else 1)


def _toggle_enable(prefix):
    en = _get_ch(prefix + '_enable', 1)
    _set_ch(prefix + '_enable', 0 if en > 0 else 1)


def _apply_note_action(action, arg):
    if action == 'select_target':
        _set_store('segment_selected_target', arg)

    elif action == 'toggle_edit_both':
        _set_store('segment_edit_both', not _edit_both())

    elif action == 'toggle_dir':
        for t in _targets():
            p = 'l' if t == 'left' else 'r'
            _toggle_dir(p)

    elif action == 'toggle_target_enable':
        for t in _targets():
            p = 'l' if t == 'left' else 'r'
            _toggle_enable(p)

    elif action == 'toggle_seg_enable':
        _set_ch('seg_enable', 0 if _get_ch('seg_enable', 1) > 0 else 1)

    elif action == 'fx':
        topic = FX_TOPICS.get(arg)
        if topic:
            _publish(topic, 1)

    _validate_segment('l')
    _validate_segment('r')


def _apply_knob(cc_num, raw_val):
    k = CC_MAP.get(cc_num)
    if not k:
        return

    v01 = _to_float_01(raw_val)

    if k in TOPIC_MIDI:
        _publish(TOPIC_MIDI[k], '{:.3f}'.format(v01))
        if k == 'k4_hue':
            _set_ch('hue', v01)
        elif k == 'k5_sat':
            _set_ch('sat', v01)
        elif k == 'k6_val':
            _set_ch('val', v01)
        return

    if k == 'k7_start':
        _set_start_for_targets(v01)
    elif k == 'k8_end':
        _set_end_for_targets(v01)
    elif k == 'k_other_start':
        _set_start_for_other(v01)
    elif k == 'k_other_end':
        _set_end_for_other(v01)


# -----------------------------
# CHOP EXEC CALLBACK
# -----------------------------
def onValueChange(channel, sampleIndex, val, prev):
    ch_name = str(channel.name)
    num = _parse_int_from_name(ch_name)
    if num is None:
        return

    if _is_cc_channel(ch_name):
        _apply_knob(num, val)
        return

    if _is_note_on(val, prev):
        binding = NOTE_MAP.get(num)
        if binding is None:
            return
        action, arg = binding
        _apply_note_action(action, arg)
    return
