"""
CHOP Execute DAT - Launchpad segment control (no mouse)

Attach this DAT to your Launchpad MIDI CHOP and enable only Value Change.
This script edits segment channels in a Constant CHOP and publishes FX topics.
"""

import re

# -----------------------------
# USER CONFIG
# -----------------------------
STATE_CHOP_PATH = 'constant1'      # CHOP with channels: seg_enable,l_start,l_end,l_dir,l_enable,r_start,r_end,r_dir,r_enable
MQTT_DAT_PATH = 'mqttclient_audio' # MQTT Client DAT used for publish(topic, payload)
PROJECT_PATH = '/project1'         # Shared storage scope for state across DATs

LED_MIN = 0
LED_MAX = 299
MIN_SEGMENT_SIZE = 2

# Launchpad layout in human XY coordinates.
# x: 1..8 left -> right
# y: 1..8 bottom -> top
#
# Your shared captures confirm this quadrant mapping in TouchDesigner MIDI In:
# - bottom-left local (1,4)  -> ch1n48
# - bottom-right local (1,4) -> ch1n80
# - top-left local (1,4)     -> ch1n64
# - top-right local (1,4)    -> ch1n96
#
# That implies:
# - within each 4x4 quadrant: +1 per column, +4 per row
# - moving to right quadrant: +32
# - moving to upper quadrant: +16
NOTE_MAP_XY = {
    (1, 8): ('toggle_seg_enable', None),
    (2, 8): ('select_target', 'left'),
    (3, 8): ('select_target', 'right'),
    (4, 8): ('toggle_edit_both', None),
    (5, 8): ('swap_lr', None),
    (6, 8): ('hard_disable_segments', None),
    (7, 8): ('save_snapshot', 1),
    (8, 8): ('load_snapshot', 1),

    (1, 7): ('move_start', -1),
    (2, 7): ('move_start', +1),
    (3, 7): ('move_end', -1),
    (4, 7): ('move_end', +1),
    (5, 7): ('toggle_dir', None),
    (6, 7): ('toggle_target_enable', None),
    (7, 7): ('set_full_range', None),
    (8, 7): ('set_center_range', None),

    (1, 6): ('set_step', 1),
    (2, 6): ('set_step', 5),
    (3, 6): ('set_step', 10),
    (4, 6): ('set_step', 25),
    (5, 6): ('set_step', 50),
    (6, 6): ('preset_left_yoga', None),
    (7, 6): ('preset_right_yoga', None),
    (8, 6): ('preset_default_v1', None),

    (1, 5): ('fx', 'center_blast'),
    (2, 5): ('fx', 'spot_left'),
    (3, 5): ('fx', 'spot_right'),
    (4, 5): ('fx', 'spot_both'),

    (1, 4): ('toggle_modifier', ('left',  0)),   # planta izquierda
    (2, 4): ('toggle_modifier', ('right', 0)),   # planta derecha
    (3, 4): ('toggle_modifier', ('both',  0)),   # planta ambas
}


def _launchpad_xy_to_note(x, y):
    if x < 1 or x > 8 or y < 1 or y > 8:
        raise ValueError('Launchpad XY out of range: ({}, {})'.format(x, y))

    local_x = ((x - 1) % 4) + 1
    local_y = ((y - 1) % 4) + 1
    right_quadrant_offset = 32 if x > 4 else 0
    top_quadrant_offset = 16 if y > 4 else 0
    # local (1,1) = 36 and local (1,4) = 48
    return 35 + local_x + ((local_y - 1) * 4) + right_quadrant_offset + top_quadrant_offset


NOTE_MAP = {
    _launchpad_xy_to_note(x, y): binding
    for (x, y), binding in NOTE_MAP_XY.items()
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


def _note_on(val, prev):
    return float(val) > 0.0 and float(prev) <= 0.0


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _to_int(v):
    try:
        return int(round(float(v)))
    except Exception:
        return 0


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


def _publish(topic, value):
    m = _mqtt()
    if m is None:
        return
    payload = str(value)
    try:
        m.publish(topic, payload.encode('utf-8'))
    except Exception:
        m.publish(topic, payload)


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


def _step_size():
    return int(_get_store('segment_step_size', 10))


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


def _move_boundary(prefix, which, direction):
    step = _step_size()
    delta = direction * step

    s = _get_ch(prefix + '_start')
    e = _get_ch(prefix + '_end')

    if which == 'start':
        s = _clamp(s + delta, LED_MIN, LED_MAX)
        if s > e - (MIN_SEGMENT_SIZE - 1):
            s = e - (MIN_SEGMENT_SIZE - 1)
    else:
        e = _clamp(e + delta, LED_MIN, LED_MAX)
        if e < s + (MIN_SEGMENT_SIZE - 1):
            e = s + (MIN_SEGMENT_SIZE - 1)

    _set_ch(prefix + '_start', _clamp(s, LED_MIN, LED_MAX))
    _set_ch(prefix + '_end', _clamp(e, LED_MIN, LED_MAX))


def _toggle_dir(prefix):
    d = _get_ch(prefix + '_dir', 1)
    _set_ch(prefix + '_dir', -1 if d >= 0 else 1)


def _toggle_enable(prefix):
    en = _get_ch(prefix + '_enable', 1)
    _set_ch(prefix + '_enable', 0 if en > 0 else 1)


def _set_range(prefix, start_val, end_val):
    _set_ch(prefix + '_start', _clamp(start_val, LED_MIN, LED_MAX))
    _set_ch(prefix + '_end', _clamp(end_val, LED_MIN, LED_MAX))
    _validate_segment(prefix)


def _save_snapshot(idx):
    snap = {
        'seg_enable': _get_ch('seg_enable', 1),
        'l_start': _get_ch('l_start', 210),
        'l_end': _get_ch('l_end', 299),
        'l_dir': _get_ch('l_dir', 1),
        'l_enable': _get_ch('l_enable', 1),
        'r_start': _get_ch('r_start', 60),
        'r_end': _get_ch('r_end', 249),
        'r_dir': _get_ch('r_dir', 1),
        'r_enable': _get_ch('r_enable', 1),
        'selected_target': _selected_target(),
        'edit_both': _edit_both(),
        'step_size': _step_size(),
    }
    _set_store('segment_snapshot_{}'.format(idx), snap)


def _load_snapshot(idx):
    key = 'segment_snapshot_{}'.format(idx)
    snap = _get_store(key, None)
    if not snap:
        return
    for k in ('seg_enable', 'l_start', 'l_end', 'l_dir', 'l_enable', 'r_start', 'r_end', 'r_dir', 'r_enable'):
        _set_ch(k, snap.get(k, _get_ch(k)))
    _set_store('segment_selected_target', snap.get('selected_target', 'left'))
    _set_store('segment_edit_both', bool(snap.get('edit_both', False)))
    _set_store('segment_step_size', int(snap.get('step_size', 10)))
    _validate_segment('l')
    _validate_segment('r')


def _apply_action(action, arg):
    if action == 'toggle_seg_enable':
        _set_ch('seg_enable', 0 if _get_ch('seg_enable', 1) > 0 else 1)

    elif action == 'select_target':
        _set_store('segment_selected_target', arg)

    elif action == 'toggle_edit_both':
        _set_store('segment_edit_both', not _edit_both())

    elif action == 'swap_lr':
        l = (_get_ch('l_start'), _get_ch('l_end'), _get_ch('l_dir'), _get_ch('l_enable'))
        r = (_get_ch('r_start'), _get_ch('r_end'), _get_ch('r_dir'), _get_ch('r_enable'))
        _set_ch('l_start', r[0]); _set_ch('l_end', r[1]); _set_ch('l_dir', r[2]); _set_ch('l_enable', r[3])
        _set_ch('r_start', l[0]); _set_ch('r_end', l[1]); _set_ch('r_dir', l[2]); _set_ch('r_enable', l[3])

    elif action == 'hard_disable_segments':
        _set_ch('seg_enable', 0)

    elif action == 'set_step':
        _set_store('segment_step_size', int(arg))

    elif action == 'move_start':
        for t in _targets():
            p = 'l' if t == 'left' else 'r'
            _move_boundary(p, 'start', int(arg))

    elif action == 'move_end':
        for t in _targets():
            p = 'l' if t == 'left' else 'r'
            _move_boundary(p, 'end', int(arg))

    elif action == 'toggle_dir':
        for t in _targets():
            p = 'l' if t == 'left' else 'r'
            _toggle_dir(p)

    elif action == 'toggle_target_enable':
        for t in _targets():
            p = 'l' if t == 'left' else 'r'
            _toggle_enable(p)

    elif action == 'set_full_range':
        for t in _targets():
            p = 'l' if t == 'left' else 'r'
            _set_range(p, 0, 299)

    elif action == 'set_center_range':
        for t in _targets():
            p = 'l' if t == 'left' else 'r'
            _set_range(p, 125, 175)

    elif action == 'preset_left_yoga':
        _set_ch('l_start', 210); _set_ch('l_end', 299); _set_ch('l_dir', 1); _set_ch('l_enable', 1)

    elif action == 'preset_right_yoga':
        _set_ch('r_start', 60); _set_ch('r_end', 249); _set_ch('r_dir', 1); _set_ch('r_enable', 1)

    elif action == 'preset_default_v1':
        _set_ch('seg_enable', 1)
        _set_ch('l_start', 210); _set_ch('l_end', 299); _set_ch('l_dir', 1); _set_ch('l_enable', 1)
        _set_ch('r_start', 60); _set_ch('r_end', 249); _set_ch('r_dir', 1); _set_ch('r_enable', 1)
        _set_store('segment_selected_target', 'left')
        _set_store('segment_edit_both', False)
        _set_store('segment_step_size', 10)

    elif action == 'save_snapshot':
        _save_snapshot(int(arg))

    elif action == 'load_snapshot':
        _load_snapshot(int(arg))

    elif action == 'toggle_modifier':
        target, bit = arg
        prefixes = ['l', 'r'] if target == 'both' else ['l' if target == 'left' else 'r']
        for p in prefixes:
            current = _get_ch(p + '_modifier', 0)
            _set_ch(p + '_modifier', current ^ (1 << bit))

    elif action == 'fx':
        topic = FX_TOPICS.get(arg)
        if topic:
            _publish(topic, 1)

    _validate_segment('l')
    _validate_segment('r')


# -----------------------------
# CHOP EXEC CALLBACK
# -----------------------------
def onValueChange(channel, sampleIndex, val, prev):
    if not _note_on(val, prev):
        return

    note = _parse_int_from_name(channel.name)
    if note is None:
        return

    binding = NOTE_MAP.get(note)
    if binding is None:
        return

    action, arg = binding
    _apply_action(action, arg)
    return
