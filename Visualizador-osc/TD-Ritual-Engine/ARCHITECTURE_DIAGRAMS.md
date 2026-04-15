# ARQUITECTURA VISUAL — BIOMECHANICS RITUAL ENGINE

**Diagramas ASCII de la estructura de nodos en TouchDesigner**

---

## 🏗️ VISTA GENERAL (5 LAYERS)

```
┌──────────────────────────────────────────────────────────────────────────┐
│                         ROOT (/project1)                                 │
│                                                                          │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌───────┐│
│  │ INPUT   │───▶│PROCESSG │───▶│GENERATN │───▶│  COMP   │───▶│OUTPUT ││
│  │  🔴     │    │   🔵    │    │   🟣    │    │   🟠    │    │  🟢  ││
│  └─────────┘    └─────────┘    └─────────┘    └─────────┘    └───────┘│
│      │              │               │               │              │    │
│   OSCIn          Normalize       Shader         Feedback        OUT    │
│   Link           Mapeo           GLSL           Post-FX         Text   │
│                  Fase            Noise                           Info   │
└──────────────────────────────────────────────────────────────────────────┘

Legend:
─────▶ = Data flow
🔴 Red = CORE input
🔵 Blue = TECH processing
🟣 Purple = ASSETS generation
🟠 Orange = OPS composition
🟢 Green = ARCHIVE output
```

---

## 📡 LAYER 1: INPUT (Puerto OSC + Ableton Link)

```
┌─────────────────────────── INPUT BASE ─────────────────────────────┐
│                                                                     │
│  ┌─────────────────┐          ┌──────────────┐                     │
│  │ oscin_biomech   │          │ ableton_link │                     │
│  │ Port: 5002      │          │ Active: ON   │                     │
│  │ UDP 127.0.0.1   │          └──────────────┘                     │
│  └────────┬────────┘                  │                            │
│           │                           │                            │
│     ┌─────┴─────┬───────────┬─────────┴──────┐                    │
│     │           │           │                │                    │
│     ▼           ▼           ▼                ▼                    │
│  ┌──────┐  ┌──────┐  ┌──────┐         ┌──────┐                   │
│  │select│  │select│  │select│         │ merge│                   │
│  │_MIND │  │_NATUR│  │_BASE │         │_PULSE│                   │
│  └───┬──┘  └───┬──┘  └───┬──┘         └───┬──┘                   │
│      │         │         │                 │                      │
│      ▼         ▼         ▼                 ▼                      │
│  ┌──────┐  ┌──────┐  ┌──────┐         ┌──────┐                   │
│  │ null │  │ null │  │ null │         │ null │                   │
│  │  OUT │  │  OUT │  │  OUT │         │  OUT │                   │
│  │_mind │  │_natur│  │_basel│         │_pulse│                   │
│  └──────┘  └──────┘  └──────┘         └──────┘                   │
│      │         │         │                 │                      │
│      └─────────┴─────────┴─────────────────┘                      │
│                     │                                              │
│                     ▼                                              │
│            Disponible para PROCESSING                             │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

Channels recibidos (ejemplos):
• biomechanics_mind_alpha      (EEG)
• biomechanics_mind_gamma      (EEG) 
• biomechanics_mind_jaw_clench (Muse Jaw)
• biomechanics_mind_gyro_x/y/z (Muse Gyro)
• biomechanics_nature_temp     (ESP32)
• biomechanics_pulse_bpm       (Python/Link)
```

---

## 🧠 LAYER 2: PROCESSING (Normalización + Control)

```
┌────────────────────── PROCESSING BASE ──────────────────────────┐
│                                                                  │
│  Referencias desde INPUT:                                       │
│  ┌────────┐  ┌────────┐  ┌────────┐                            │
│  │ref_MIND│  │ref_NAT │  │ref_PULS│                            │
│  └────┬───┘  └────┬───┘  └────┬───┘                            │
│       │           │           │                                 │
│  ┌────┴───────────┴───────────┴────┐                           │
│  │                                  │                           │
│  │  ┌──────────┐  ┌──────────┐     │                           │
│  │  │normalize │  │normalize │     │                           │
│  │  │  _alpha  │  │  _gamma  │     │... (más Math CHOPs)       │
│  │  │ 0-3 → .1 │  │ 0-3 → .1 │     │                           │
│  │  └────┬─────┘  └────┬─────┘     │                           │
│  │       │             │            │                           │
│  │  ┌────┴──────┐ ┌────┴──────┐    │                           │
│  │  │normalize  │ │jaw_to_    │    │                           │
│  │  │  _temp    │ │ feedback  │    │                           │
│  │  │22-32→.5-2 │ │ 0-1→0-.4  │    │                           │
│  │  └────┬──────┘ └────┬──────┘    │                           │
│  │       │             │            │                           │
│  └───────┼─────────────┼────────────┘                           │
│          │             │                                        │
│          ▼             ▼                                        │
│      ┌──────┐      ┌──────┐                                    │
│      │ null │      │ null │      ...  ┌───────────────┐        │
│      │ OUT  │      │ OUT  │          │ phase_selector│        │
│      │_alpha│      │_jaw  │          │ Const CHOP    │        │
│      └──────┘      └──────┘          │ Value: 0-3    │        │
│          │             │              └───────┬───────┘        │
│          └─────────────┴──────────────────────┘                │
│                        │                                        │
│                        ▼                                        │
│               Disponible para GENERATION                       │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘

Normalización:
Alpha:  [0.0 - 3.0] → [0.0 - 1.0]  (Z-Score → normalized)
Gamma:  [0.0 - 3.0] → [0.0 - 1.0]
Temp:   [22 - 32°C] → [0.5 - 2.0]  (speed multiplier)
Jaw:    [0.0 - 1.0] → [0.0 - 0.4]  (feedback amount, max 40%)
```

---

## 🌿 LAYER 3: GENERATION (Shader + Texturas)

```
┌─────────────────────── GENERATION BASE ────────────────────────────┐
│                                                                     │
│  Referencias desde PROCESSING:                                     │
│  ┌─────┐  ┌─────┐  ┌──────┐  ┌─────┐                              │
│  │r_alp│  │r_gam│  │r_temp│  │r_pha│                              │
│  └──┬──┘  └──┬──┘  └───┬──┘  └──┬──┘                              │
│     │        │         │        │                                  │
│     │        │         │        └──────────────┐                   │
│     │        │         │                       │                   │
│  ┌──▼────────▼─────────▼──┐                   │                   │
│  │  SHADER UNIFORMS       │                   │                   │
│  │  (conectados abajo)    │                   │                   │
│  └────────────────────────┘                   │                   │
│                                                │                   │
│  Generación de textura base:                  │                   │
│                                                │                   │
│  ┌──────────┐          ┌──────────┐           │                   │
│  │  noise   │          │   ramp   │           │                   │
│  │ _organic │          │  _base   │           │                   │
│  │  Perlin  │          │ Tierra→  │           │                   │
│  │  Animado │          │  Moho    │           │                   │
│  └────┬─────┘          └────┬─────┘           │                   │
│       │                     │                 │                   │
│       └──────┬──────────────┘                 │                   │
│              ▼                                 │                   │
│       ┌─────────────┐                         │                   │
│       │  composite  │                         │                   │
│       │comp_base_org│  Multiply               │                   │
│       └──────┬──────┘                         │                   │
│              │                                 │                   │
│              ▼                                 │                   │
│       ┌─────────────┐                         │                   │
│       │    GLSL     │ ◀───────────────────────┘                   │
│       │shader_ritual│   Uniforms:                                 │
│       │             │   • uAlpha (calma)                          │
│       │ 4 FASES:    │   • uGamma (glitch)                         │
│       │ Paranoia    │   • uPhase (0-3)                            │
│       │ Void        │   • uTime (absTime)                         │
│       │ Trance      │   • sOrganic (texture)                      │
│       │ Retorno     │                                             │
│       └──────┬──────┘                                             │
│              │                                                     │
│              ▼                                                     │
│       ┌─────────────┐                                             │
│       │    null     │                                             │
│       │OUT_shader   │                                             │
│       │  _ritual    │                                             │
│       └─────────────┘                                             │
│              │                                                     │
│              ▼                                                     │
│      Disponible para COMPOSITION                                  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

Shader Routing por Fase:
Phase 0 (PARANOIA):  Distorsión alta, glitch, naranja
Phase 1 (VOID):      Threshold alto, blanco clínico
Phase 2 (TRANCE):    Azul tech, movimiento suave
Phase 3 (RETORNO):   Saturación, pulso naranja
```

---

## 🔮 LAYER 4: COMPOSITION (Feedback + Post-FX)

```
┌──────────────────── COMPOSITION BASE ───────────────────────┐
│                                                              │
│  Referencias:                                               │
│  ┌────────┐  ┌─────────┐  ┌────────┐                       │
│  │ref_shad│  │ref_jaw  │  │ref_gyro│                       │
│  └────┬───┘  └────┬────┘  └────┬───┘                       │
│       │           │            │                            │
│       │           │            │                            │
│       │      ┌────▼────────────▼────┐                       │
│       │      │   feedback_ritual    │                       │
│       ├─────▶│   Target: ref_shader │                       │
│       │      │   Feedback: me       │                       │
│       │      │   Amount ← jaw (expr)│                       │
│       │      │   Trans X/Y ← gyro   │                       │
│       │      └──────────┬───────────┘                       │
│       │                 │                                   │
│       └────────┬────────┘                                   │
│                ▼                                             │
│         ┌────────────┐                                      │
│         │ composite  │  Add                                 │
│         │shader+feed │                                      │
│         └──────┬─────┘                                      │
│                │                                             │
│        ┌───────┴────────┐                                   │
│        ▼                ▼                                   │
│   ┌─────────┐      ┌─────────┐                             │
│   │  bloom  │      │  edge   │                             │
│   │ _subtle │      │ _detect │  (opcional)                 │
│   └────┬────┘      └────┬────┘                             │
│        │                │                                   │
│        └────────┬───────┘                                   │
│                 ▼                                            │
│         ┌──────────────┐                                    │
│         │  composite   │  Screen                            │
│         │comp_post_fx  │  Opacity2: 0.2                     │
│         └───────┬──────┘                                    │
│                 │                                            │
│                 ▼                                            │
│         ┌──────────────┐                                    │
│         │     null     │                                    │
│         │OUT_final_comp│                                    │
│         └──────────────┘                                    │
│                 │                                            │
│                 ▼                                            │
│         Disponible para OUTPUT                              │
│                                                              │
└──────────────────────────────────────────────────────────────┘

Feedback Ritual:
• Jaw Clench → Amount (0-40%)
• Gyro X     → Translate X (±5%)
• Gyro Y     → Translate Y (±5%)

Comportamiento:
Jaw relajado → Sin feedback (limpio, VOID)
Jaw tenso    → Feedback aumenta (distorsión, PARANOIA)
Gyro         → Desplaza feedback (mareo controlado)
```

---

## 📺 LAYER 5: OUTPUT (Proyección + Info)

```
┌───────────────────────── OUTPUT BASE ─────────────────────────┐
│                                                                │
│  Referencia:                                                  │
│  ┌──────────────┐                                             │
│  │ref_final_comp│                                             │
│  └───────┬──────┘                                             │
│          │                                                     │
│          ├────────────────┬─────────────────┐                 │
│          ▼                ▼                 ▼                 │
│   ┌────────────┐   ┌────────────┐   ┌────────────┐           │
│   │    out     │   │    text    │   │    info    │           │
│   │OUT_proyecc │   │  _overlay  │   │_osc_channel│           │
│   │            │   │  _metrics  │   │            │           │
│   │ Fullscreen │   │            │   │ Debugging  │           │
│   │  (F1)      │   │ Temp, Alpha│   │ OSC List   │           │
│   └────────────┘   │ Phase, etc │   └────────────┘           │
│                    └────────────┘                             │
│                                                                │
│  Overlay (opcional):                                          │
│  ┌─────────────────────────────────────┐                      │
│  │ BIOMECHANICS — RITUAL ENGINE        │                      │
│  │ Phase: VOID | Alpha: 0.45           │                      │
│  │ Temp: 24°C  | BPM: 72               │                      │
│  └─────────────────────────────────────┘                      │
│                                                                │
└────────────────────────────────────────────────────────────────┘

Output Modes:
• OUT TOP → Proyector/Display principal
• Text TOP → Overlay de métricas (opcional)
• Info DAT → Debugging de channels OSC
• Movie File Out (futuro) → Grabación de performance
```

---

## 🔄 FLUJO DE DATOS COMPLETO (End-to-End)

```
┌─────┐                 ┌─────┐                 ┌─────┐
│MUSE2│───Bluetooth────▶│Mind │───OSC (5002)───▶│py-v │
│ EEG │                 │Monit│                 │  26 │
└─────┘                 └─────┘                 └──┬──┘
                                                   │
   ┌───────────────────────────────────────────────┘
   │ OSC Messages
   │ /biomechanics/mind/{signal}
   │
   ▼
┌──────────────────────────────────────────────────────────┐
│                    TOUCHDESIGNER                         │
│                                                          │
│  INPUT → PROCESSING → GENERATION → COMPOSITION → OUTPUT │
│  (OSCIn)  (Normalize)   (Shader)    (Feedback)   (OUT)  │
│    │         │             │            │           │    │
│    └─────────┴─────────────┴────────────┴───────────┘    │
│                      │                                    │
│                      ▼                                    │
│              Visual Output                               │
│              (Proyector)                                 │
└──────────────────────────────────────────────────────────┘
              │
              ▼
      ┌──────────────┐
      │ Tu Percepción│
      │   Visual     │
      └──────────────┘
              │
              └──────────────────────┐
                                     │ Feedback Loop
                                     │ (Consciencia)
                                     │
                                     ▼
                              ┌──────────────┐
                              │ Estado Mental│◀──┐
                              │(Alpha, Gamma)│   │
                              └──────┬───────┘   │
                                     │           │
                                     └───────────┘
                                   Ritual Loop
```

---

## 🎛️ CONTROL FLOW (Teclas / MIDI / Bioseñales)

```
┌─────────────────── INPUTS DE CONTROL ───────────────────┐
│                                                          │
│  ┌──────────┐   ┌──────────┐   ┌──────────────┐        │
│  │ Teclado  │   │   MIDI   │   │  Bioseñales  │        │
│  │  1-4     │   │Launchpad │   │ Alpha, Gamma │        │
│  └────┬─────┘   └────┬─────┘   └──────┬───────┘        │
│       │              │                 │                │
│       │              │                 │                │
│       ▼              ▼                 ▼                │
│  ┌─────────────────────────────────────────┐            │
│  │        PROCESSING/phase_selector        │            │
│  │        (Constant CHOP Value: 0-3)       │            │
│  │                                          │            │
│  │  Manual Override ◀────────┬────────▶ Auto │          │
│  │  (Instant change)         │         (Smooth)│        │
│  └───────────────┬───────────────────────────┘          │
│                  │                                       │
│                  ▼                                       │
│     ┌───────────────────────────┐                       │
│     │   GENERATION/shader_ritual│                       │
│     │   (uPhase uniform)        │                       │
│     └───────────┬───────────────┘                       │
│                 │                                        │
│                 ▼                                        │
│         Visual Output Changes                           │
│                                                          │
└──────────────────────────────────────────────────────────┘

Phase Mapping:
0 = PARANOIA  → Keyboard: 1 | MIDI: Note 56 | Auto: Gamma > 0.8
1 = VOID      → Keyboard: 2 | MIDI: Note 57 | Auto: Alpha > 0.7
2 = TRANCE    → Keyboard: 3 | MIDI: Note 58 | Auto: Alpha 0.4-0.7
3 = RETORNO   → Keyboard: 4 | MIDI: Note 59 | Auto: Alpha < 0.4 + Temp > 28
```

---

## 🧬 BIOSEÑALES → VISUAL MAPPING

```
┌──────────── SEÑAL ─────────────┬────────── EFECTO VISUAL ──────────┐
│                                │                                   │
│  Alpha (Calma Mental)          │  Luma/Opacity control             │
│  [0.0 - 3.0] Z-Score           │  ↑ Alpha → Más limpio/translúcido │
│          ├─────────────────────▶  En VOID: Más blanco              │
│          │                     │  En TRANCE: Menos azul tech        │
│          └─────────────────────▶  En shader: uAlpha uniform         │
│                                │                                   │
├────────────────────────────────┼───────────────────────────────────┤
│                                │                                   │
│  Gamma (Concentración)         │  Glitch trigger                   │
│  [0.0 - 3.0] Z-Score           │  > 0.75 → Glitches horizontales   │
│          ├─────────────────────▶  Chromatic aberration             │
│          │                     │  Scan lines                       │
│          └─────────────────────▶  En shader: if (uGamma > 0.75)    │
│                                │                                   │
├────────────────────────────────┼───────────────────────────────────┤
│                                │                                   │
│  Jaw Clench (Tensión)          │  Feedback amount                  │
│  [0.0 - 1.0]                   │  0% (relax) → 40% (tenso)         │
│          ├─────────────────────▶  Aumenta distorsión/echo          │
│          └─────────────────────▶  feedback_ritual.par.feedback     │
│                                │                                   │
├────────────────────────────────┼───────────────────────────────────┤
│                                │                                   │
│  Gyro X/Y (Movimiento Cabeza)  │  Feedback displacement            │
│  [-1.0 - +1.0]                 │  Desplaza feedback ±5%            │
│          ├─────────────────────▶  Gyro X → Translate X             │
│          └─────────────────────▶  Gyro Y → Translate Y             │
│                                │                                   │
├────────────────────────────────┼───────────────────────────────────┤
│                                │                                   │
│  Temp (Ambiente)               │  Speed control                    │
│  [22 - 32°C]                   │  22°C → 0.5x (lento, hipnótico))  │
│          ├─────────────────────▶  32°C → 2.0x (rápido, paranoia)   │
│          └─────────────────────▶  Anima noise/shader timing        │
│                                │                                   │
└────────────────────────────────┴───────────────────────────────────┘
```

---

**v1.0 — Marzo 2026**  
*Mapas para navegar el Sistema Vivo.*  
🧬🌿⚡
