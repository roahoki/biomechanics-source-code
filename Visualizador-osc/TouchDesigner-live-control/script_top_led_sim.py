"""
Script TOP - LED Simulator
Resolution: 1200 x 80  |  cookType: Always
Reads constant1 and draws both strips (left=pillarL, right=ring).
"""

import numpy as np

LED_COUNT = 300
STATE_CHOP = 'constant1'


def _read(name, fallback=0.0):
    c = op(STATE_CHOP)
    if c is None:
        return fallback
    ch = c[name]
    if ch is not None:
        try:
            return float(ch.eval())
        except Exception:
            pass
    for i in range(64):
        pn = getattr(c.par, 'name{}'.format(i), None)
        pv = getattr(c.par, 'value{}'.format(i), None)
        if pn is None or pv is None:
            break
        if str(pn.eval()) == name:
            return float(pv.eval())
    return fallback


def _hsv(h, s, v):
    h = float(h) % 1.0
    s = max(0.0, min(1.0, float(s)))
    v = max(0.0, min(1.0, float(v)))
    if s == 0.0:
        return v, v, v
    i = int(h * 6)
    f = h * 6.0 - i
    p = v * (1.0 - s)
    q = v * (1.0 - f * s)
    t = v * (1.0 - (1.0 - f) * s)
    lut = [(v,t,p),(q,v,p),(p,v,t),(p,q,v),(t,p,v),(v,p,q)]
    return lut[i % 6]


def _draw_strip(out, y0, y1, seg_start, seg_end, seg_en, is_start_cursor, is_end_cursor, color, w):
    for led in range(LED_COUNT):
        x0 = int(led * w / LED_COUNT)
        x1 = int((led + 1) * w / LED_COUNT)
        if x1 <= x0:
            x1 = x0 + 1

        if led == seg_start and is_start_cursor:
            c = (1.0, 1.0, 1.0)       # cursor blanco inicio
        elif led == seg_end and is_end_cursor:
            c = (0.8, 0.8, 1.0)       # cursor azulado fin
        elif seg_en and seg_start <= led <= seg_end:
            c = color
        else:
            c = (0.04, 0.04, 0.04)    # apagado

        out[y0:y1, x0:x1, 0] = c[0]
        out[y0:y1, x0:x1, 1] = c[1]
        out[y0:y1, x0:x1, 2] = c[2]


def cook(scriptOp):
    w = scriptOp.width
    h = scriptOp.height

    seg_en  = _read('seg_enable', 1) > 0
    l_start = int(_read('l_start', 0))
    l_end   = int(_read('l_end', 299))
    l_en    = seg_en and _read('l_enable', 1) > 0
    r_start = int(_read('r_start', 0))
    r_end   = int(_read('r_end', 299))
    r_en    = seg_en and _read('r_enable', 1) > 0

    hue = _read('hue', 0.08)
    sat = _read('sat', 0.85)
    val = _read('val', 0.85)
    rr, gg, bb = _hsv(hue, sat, val)
    seg_color = (rr, gg, bb)

    out = np.zeros((h, w, 4), dtype=np.float32)
    out[:, :, 3] = 1.0
    out[:, :, 0:3] = 0.04  # fondo oscuro

    gap = 4
    half = h // 2

    # Franja superior = left (pillarL)
    _draw_strip(out, gap, half - gap,
                l_start, l_end, l_en,
                True, True, seg_color, w)

    # Franja inferior = right (ring)
    _draw_strip(out, half + gap, h - gap,
                r_start, r_end, r_en,
                True, True, seg_color, w)

    # Etiquetas L / R como columna de 4px en el borde izquierdo
    label_color = (0.5, 0.5, 0.5)
    out[gap:half-gap, 0:3, 0:3] = label_color if l_en else (0.15, 0.05, 0.05)
    out[half+gap:h-gap, 0:3, 0:3] = label_color if r_en else (0.15, 0.05, 0.05)

    scriptOp.copyNumpyArray(out)
