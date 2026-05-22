#!/usr/bin/env python3
"""
Generador del icono AYANAMI.

Renderiza un PNG 1024×1024 con la identidad visual del orquestador:
5 orbes en pentágono (las bandas cerebrales) orbitando un núcleo pálido,
sobre fondo oscuro con un anillo orbital sutil.

Colores extraídos del mapeo neurocientífico Russell × Hering × Niedermeyer
usado en el resto del proyecto (ver brain-audio-engine y BrainVisualOrbital).

Uso:
    python generate_icon.py        # genera AYANAMI_icon_1024.png

Después se convierte a .icns con sips + iconutil (ver build_app.sh).
"""

from PIL import Image, ImageDraw, ImageFilter
import math
import os

SIZE = 1024

# Colores neurocientíficos de las 5 bandas (RGB)
BANDS = [
    ('delta', (123,  45,  38)),   # oxblood — profundidad / sueño
    ('theta', ( 75,  55, 137)),   # indigo — meditación interna
    ('alpha', ( 63, 166, 124)),   # teal — calma / equilibrio
    ('beta',  (216, 154,  42)),   # ámbar — activación cognitiva
    ('gamma', (232, 215, 168)),   # oro pálido — integración perceptual
]


def render():
    cx, cy = SIZE // 2, SIZE // 2

    # ── Capa base con rounded rect (squircle-like) ───────────────────────────
    # macOS recomienda un radio ~22% del canvas para verse natural junto a
    # los íconos del sistema.
    corner_radius = int(SIZE * 0.224)

    img = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([0, 0, SIZE - 1, SIZE - 1],
                           radius=corner_radius, fill=(6, 6, 10, 255))

    # ── Glow azul-violáceo sutil hacia el centro ─────────────────────────────
    glow = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    for r in range(SIZE // 2, 0, -10):
        a = max(0, int(35 * (1 - r / (SIZE / 2)) ** 1.5))
        glow_draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                          fill=(30, 25, 70, a))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    img = Image.alpha_composite(img, glow)

    # ── Anillo orbital sutil ─────────────────────────────────────────────────
    ring_radius = int(SIZE * 0.32)
    ring = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    ring_draw = ImageDraw.Draw(ring)
    ring_draw.ellipse(
        [cx - ring_radius, cy - ring_radius, cx + ring_radius, cy + ring_radius],
        outline=(255, 255, 255, 28), width=2
    )
    ring = ring.filter(ImageFilter.GaussianBlur(1.2))
    img = Image.alpha_composite(img, ring)

    # ── 5 orbes distribuidos en pentágono ─────────────────────────────────────
    # Comenzamos en -90° (arriba) y rotamos sentido horario.
    start_angle = -math.pi / 2

    for i, (_, color) in enumerate(BANDS):
        angle = start_angle + (i * 2 * math.pi / 5)
        x = cx + math.cos(angle) * ring_radius
        y = cy + math.sin(angle) * ring_radius

        orb_radius = int(SIZE * 0.085)   # ~87px en 1024

        # Halo amplio que se desvanece — múltiples círculos con alpha decreciente
        halo = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
        halo_draw = ImageDraw.Draw(halo)
        max_halo = orb_radius * 4
        steps = 30
        for step in range(steps):
            t = step / steps
            r_step = int(max_halo * (1 - t))
            a = int(160 * (t ** 2))
            halo_draw.ellipse(
                [x - r_step, y - r_step, x + r_step, y + r_step],
                fill=(*color, a)
            )
        halo = halo.filter(ImageFilter.GaussianBlur(8))
        img = Image.alpha_composite(img, halo)

        # Orbe sólido con highlight especular arriba-izquierda
        orb = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
        orb_draw = ImageDraw.Draw(orb)
        orb_draw.ellipse(
            [x - orb_radius, y - orb_radius, x + orb_radius, y + orb_radius],
            fill=(*color, 255)
        )
        # Highlight más brillante (color +60 en cada canal, clampeado)
        bright = tuple(min(255, c + 70) for c in color)
        hl_off = orb_radius // 3
        hl_r   = orb_radius // 2
        orb_draw.ellipse(
            [x - hl_off - hl_r, y - hl_off - hl_r,
             x - hl_off + hl_r, y - hl_off + hl_r],
            fill=(*bright, 180)
        )
        # Suavizar el highlight
        orb = orb.filter(ImageFilter.GaussianBlur(1.5))
        img = Image.alpha_composite(img, orb)

    # ── Núcleo central pálido — el ancla gravitacional ───────────────────────
    core = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    core_draw = ImageDraw.Draw(core)
    core_r_max = int(SIZE * 0.05)  # ~51px
    # Construir un degradado radial manualmente
    for r_step in range(core_r_max * 3, 0, -2):
        t = r_step / (core_r_max * 3)
        a = int(110 * (1 - t) ** 2.5)
        core_draw.ellipse(
            [cx - r_step, cy - r_step, cx + r_step, cy + r_step],
            fill=(245, 235, 220, a)
        )
    core = core.filter(ImageFilter.GaussianBlur(3))
    img = Image.alpha_composite(img, core)

    # Punto central duro
    dot = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    ImageDraw.Draw(dot).ellipse(
        [cx - core_r_max // 2, cy - core_r_max // 2,
         cx + core_r_max // 2, cy + core_r_max // 2],
        fill=(250, 245, 235, 220)
    )
    dot = dot.filter(ImageFilter.GaussianBlur(2))
    img = Image.alpha_composite(img, dot)

    # ── Recorte final al rounded rect (por si hay glow que se sale) ──────────
    mask = Image.new('L', (SIZE, SIZE), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, SIZE - 1, SIZE - 1],
                                           radius=corner_radius, fill=255)
    final = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    final.paste(img, (0, 0), mask=mask)

    return final


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, 'AYANAMI_icon_1024.png')
    img = render()
    img.save(out)
    print(f'✓ Saved {out}')
