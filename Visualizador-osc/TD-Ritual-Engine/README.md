# BIOMECHANICS — RITUAL ENGINE para TouchDesigner

**Motor visual reactivo para performance en vivo integrado con bioseñales (Muse 2)**

---

## 🔮 CONCEPTO

Sistema de visualización generativa basado en Cyber-Ritualismo y Post-Apocalipsis Orgánico. No usa video pre-renderizado — el mundo visual es completamente generado en tiempo real mediante shaders GLSL y geometría procedural modulada por:

- **NODO MENTE**: EEG (Delta/Theta/Alpha/Beta/Gamma), Giroscopio, Jaw Clench
- **NODO NATURALEZA**: Sensores de planta (capacitivo, conductividad), Temperatura ambiente
- **NODO PULSO**: BPM (Ableton Link) + timing

---

## 📋 REQUISITOS

### Software
- **TouchDesigner 2023.11760+** (versión no-comercial funciona)
- **Python 3.9+** con pythonosc, numpy, scipy
- **Muse 2** + App compatible (Mind Monitor, Muse Direct)
- **Ableton Live 12** (opcional, para Link sync)

### Hardware
- Muse 2 EEG headband
- ESP32 con sensores de planta (opcional — ver `/ESP32-base`)
- Proyector / Display para output

---

## 🏗️ ARQUITECTURA DE NODOS

```
┌────────────────────────────────────────────────────────────────┐
│ INPUT                                                          │
│  ├─ OSCIn CHOP (puerto 5002) ← py-v26-multichannel.py        │
│  ├─ Ableton Link CHOP (sincronización BPM)                    │
│  └─ Selects (MIND | NATURE | PULSE | BASELINE)                │
└────────────────────────────────────────────────────────────────┘
                          ↓
┌────────────────────────────────────────────────────────────────┐
│ PROCESSING                                                     │
│  ├─ Math CHOPs (normalización 0-1)                            │
│  │   ├─ Alpha → Luma/Opacity control                          │
│  │   ├─ Gamma → Glitch triggers (threshold 0.75)              │
│  │   ├─ Temp → Speed playback (22°C=0.5x, 32°C=2.0x)          │
│  │   ├─ Jaw Clench → Feedback amount (0-40%)                  │
│  │   └─ Gyro XYZ → Feedback displacement                      │
│  └─ Phase Selector (Constant CHOP: 0=Paranoia, 1=Void, etc)   │
└────────────────────────────────────────────────────────────────┘
                          ↓
┌────────────────────────────────────────────────────────────────┐
│ GENERATION                                                     │
│  ├─ Noise TOPs (Perlin, modulado por Alpha)                   │
│  ├─ Ramp TOP (Tierra → Verde Moho, según paleta)              │
│  ├─ Composite (Noise × Ramp = base orgánica)                  │
│  └─ GLSL Shader Ritual (4 fases implementadas)                │
│      ├─ Fase 0 PARANOIA: Distorsión, glitch, naranja          │
│      ├─ Fase 1 VOID: Blanco clínico, threshold, limpio        │
│      ├─ Fase 2 TRANCE: Azul tech, movimiento suave            │
│      └─ Fase 3 RETORNO: Saturación, pulso naranja             │
└────────────────────────────────────────────────────────────────┘
                          ↓
┌────────────────────────────────────────────────────────────────┐
│ COMPOSITION                                                    │
│  ├─ Feedback TOP (Jaw → amount, Gyro → desplazamiento)        │
│  ├─ Bloom (Gaussian blur sutil)                               │
│  ├─ Edge Detect (Sobel, para fases Paranoia/Sombra)           │
│  └─ Composite final (Original + Post-FX)                      │
└────────────────────────────────────────────────────────────────┘
                          ↓
┌────────────────────────────────────────────────────────────────┐
│ OUTPUT                                                         │
│  ├─ OUT TOP (proyección)                                      │
│  ├─ Text TOP (overlay de métricas: Temp, Alpha, Phase)        │
│  └─ Info DAT (debugging OSC channels)                         │
└────────────────────────────────────────────────────────────────┘
```

---

## 🚀 INSTALACIÓN RÁPIDA

### MÉTODO 1: Script Automatizado (⚠️ Experimental)

1. Abre TouchDesigner
2. Abre el **Textport** (Alt+T en Windows, Cmd+T en Mac)
3. Ejecuta:
   ```python
   run("/Users/tomas/Documents/GitHub/biomechanics-source-code/Visualizador-osc/TD-Ritual-Engine/RITUAL_ENGINE_BUILDER.py")
   ```
4. La red se construirá automáticamente

### MÉTODO 2: Setup Manual (Recomendado)

Sigue las instrucciones detalladas en [`MANUAL_SETUP.md`](./MANUAL_SETUP.md)

---

## 🎛️ CONTROL EN VIVO

### Cambiar Fase Ritual
Presiona las teclas **1-4** en tu teclado (o configura MIDI):
- **1** = PARANOIA (distorsión, glitch, naranja)
- **2** = VOID (limpio, blanco clínico, threshold alto)
- **3** = TRANCE (azul tech, movimiento suave)
- **4** = RETORNO (saturación, pulso naranja, liberación)

### Control Bioseñales (Automático desde py-v26)
- **Alpha (calma mental)** → Controla opacity/pureza del visual
- **Gamma (picos de concentración)** → Trigger de glitch (cuando > 0.75)
- **Temperatura (22-32°C)** → Velocidad de animación (sin video, afecta noise/shader)
- **Jaw Clench (0-1)** → Cantidad de feedback (0% relajado, 40% tenso)
- **Gyro XYZ** → Desplazamiento del feedback (sensación de mareo controlado)

### Ableton Link
1. Activa Link en Ableton Live
2. En TD: `INPUT/ableton_link` → Parameter `Active` = ON
3. El BPM se sincronizará automáticamente

---

## 📡 TABLA DE RUTEO OSC

| Ruta OSC | Origen | Uso en TD |
|----------|--------|-----------|
| `/biomechanics/mind/alpha` | Muse EEG | PROCESSING/normalize_alpha → Shader uAlpha |
| `/biomechanics/mind/gamma` | Muse EEG | PROCESSING/normalize_gamma → Glitch trigger |
| `/biomechanics/mind/jaw_clench` | Muse Jaw | PROCESSING/jaw_to_feedback → Feedback amount |
| `/biomechanics/mind/gyro_x/y/z` | Muse Gyro | PROCESSING/select_gyro → Feedback displacement |
| `/biomechanics/nature/temp` | ESP32 | PROCESSING/normalize_temp → Speed control |
| `/biomechanics/nature/conductivity` | ESP32 | (Sin mapeo actual, disponible para expansión) |
| `/biomechanics/pulse/bpm` | Ableton/Python | PROCESSING/merge_PULSE → Timing (futuro) |
| `/biomechanics/baseline/eeg/{band}/mu` | Python | Baseline values (logging/reference) |

**Nota**: py-v26 envía a **127.0.0.1:5002** por defecto. Verificar en `INPUT/oscin_biomechanics`.

---

## 🎨 PALETA DE COLORES (Soul Prompt §2)

Colores RGB implementados en shaders:

```python
'base': [0.545, 0.451, 0.333]       # Tierra/Café
'vegetation': [0.227, 0.302, 0.227]  # Verde moho oscuro
'tech_blue': [0.0, 0.659, 0.910]     # Azul eléctrico (datos)
'rupture_orange': [1.0, 0.420, 0.208] # Naranja (ruptura)
'void_white': [1.0, 1.0, 1.0]        # Blanco clínico
'concrete': [0.353, 0.353, 0.353]    # Gris concreto
```

**Guardrail**: NO usar morados/rosas cyberpunk genéricos.

---

## 🐛 TROUBLESHOOTING

### No recibo datos OSC en TD
1. Verificar que py-v26-multichannel.py esté corriendo
2. En TD: Info DAT (`OUTPUT/info_osc_channels`) debe mostrar channels activos
3. Verificar puerto: `INPUT/oscin_biomechanics` → Parameter `Port` = **5002**
4. Firewall: permitir Python y TD en puerto 5002

### Ableton Link no sincroniza
1. TD y Ableton deben estar en la misma red local
2. En TD: `INPUT/ableton_link` → Parameter `Active` = ON
3. En Ableton: Preferences → Link/Tempo/MIDI → Link ON

### Performance bajo / lag visual
1. Reducir resolución en shader: `GENERATION/shader_ritual` → Rezolution 1280x720
2. Simplificar feedback: `COMPOSITION/feedback_ritual` → Target Resolution menor
3. Desactivar post-FX innecesarios (bloom, edge detect)

### Glitch no se activa con Gamma
1. Verificar threshold en shader (línea que chequea `uGamma > 0.75`)
2. Ver valores de Gamma en tiempo real: Textport → `print(op('INPUT/oscin_biomechanics')['biomechanics_mind_gamma'])`

---

## 🔧 PERSONALIZACIÓN

### Agregar nuevo efecto visual
1. Crear nuevo TOP en `GENERATION/`
2. Conectar uniforms desde `PROCESSING/` (refs a CHOPs)
3. Composite en `COMPOSITION/`

### Cambiar paleta de colores
Editar shader GLSL en `GENERATION/shader_ritual`:
```glsl
// Ejemplo: Cambiar color de Fase TRANCE
vec3 techBlue = vec3(0.0, 0.659, 0.910);  // ← Modificar aquí
```

### Agregar control MIDI (ej: Launchpad)
1. Crear `midiin CHOP` en `INPUT/`
2. Select por note number (0-127)
3. Mapear a `PROCESSING/phase_selector` via script

---

## 📚 ARCHIVOS INCLUIDOS

```
TD-Ritual-Engine/
├── README.md (este archivo)
├── RITUAL_ENGINE_BUILDER.py (constructor automatizado)
├── MANUAL_SETUP.md (guía paso a paso manual)
├── shaders/
│   ├── ritual_shader.glsl (shader principal con 4 fases)
│   └── feedback_displacement.glsl (shader para feedback orgánico)
└── assets/
    └── paleta_biomechanics.png (referencia visual de colores)
```

---

## 🩸 FILOSOFÍA DEL SISTEMA

Del Soul Prompt:
> "Traducción simbiótica entre tecnología y vegetación: caos húmedo, preciso y espiritual. El relicario de plata funerario — ancla emocional y puente con el mundo espiritual. Núcleo que humaniza la frialdad de los datos."

Este motor visual **no decora** las bioseñales — las **traduce**. Cada pixel responde a la simbiosis entre mente, planta y máquina segundo a segundo.

### Las Cuatro Fases del Ritual:
1. **PARANOIA**: Ataque a la mente (ruido, glitch, disonancia)
2. **VOID**: Desconexión clínica (White Cube, contención)
3. **TRANCE**: Gestión mental, hipnosis, expansión física
4. **RETORNO**: Baile/liberación, gratitud y plenitud

---

## 📞 SOPORTE

- Issues/Bugs: [GitHub Issues](https://github.com/biomechanics)
- Documentación técnica: `/biomechanics-system/docs/`
- Soul Prompt completo: `/biomechanics-system/BIOMECHANICS_SOUL_PROMPT.md`

---

**v1.0 — Marzo 2026**  
*El Sistema Vivo respira contigo.*  
🧬🌿⚡
