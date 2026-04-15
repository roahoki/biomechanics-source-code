# NOTAS TÉCNICAS Y EXPANSIÓN FUTURA

**Consideraciones avanzadas para el Ritual Engine**

---

## 🎯 ESTADO ACTUAL DEL SISTEMA

### ✅ Implementado
- [x] Recepción OSC de bioseñales (Muse 2)
- [x] Normalización y mapeo de Alpha/Gamma/Jaw/Gyro/Temp
- [x] Shader GLSL con 4 fases rituales
- [x] Feedback controlado por bioseñales
- [x] Post-FX (Bloom, Edge Detect)
- [x] Sincronización Ableton Link
- [x] Control manual de fase (teclado 1-4)

### ⚠️ Experimental/Sin Implementar
- [ ] PPG → BPM real-time (py-v26 tiene detección básica)
- [ ] Sensores ESP32 (planta, conductividad, humedad)
- [ ] Modo multicanal EEG (4 canales individuales TP9/AF7/AF8/TP10)
- [ ] MIDI control externo (Launchpad, Push)
- [ ] Grabación de performance (Movie File Out)
- [ ] Presets/Snapshots de calibración
- [ ] Geometría 3D reactiva (SOPs + Instancing)

---

## 🚀 EXPANSIONES PROPUESTAS

### 1. INTEGRACIÓN CON GOOGLE VEO (Materia Prima Pre-renderizada)

**Concepto**: Usar los 200 créditos mensuales de Veo para generar "activos instrumentales" (según propuesta inicial) y combinarlos con el mundo generativo.

#### Flujo propuesto:
```
Google Veo → Render videos (Luma Mattes, Texturas orgánicas)
      ↓
Movie File In TOP (TD)
      ↓
Speed TOP ← Control por Temp (22°C=0.5x, 32°C=2.0x)
      ↓
Time Slice TOP ← MIDI Pad Hold (freeze frame)
      ↓
Composite con Shader Ritual (Multiply/Screen)
```

#### Consideraciones:
- **Veo genera 5-10s clips** → Usar solo para transiciones/overlays, no como base principal
- **Luma Mattes son críticos** → Alta prioridad en los 200 créditos
- **Sincronización con fases**: Pre-renderizar assets específicos por fase (ej: video "VOID_clinical_white.mp4")

#### Prompts prioritarios (según arquitectura previa):
1. `LUMA_01_VOID` — Moss growth sobre white cube (Luma Matte)
2. `LUMA_02_FLESH` — Skin breathing con sensors (Luma Matte)
3. `TEXTURE_01_RUST` — Agua condensando en metal oxidado (loop)
4. `SCENE_01_DATACENTER` — Datacenter inundado con raíces (establishing shot)

**Implementación en TD**:
- Crear carpeta `GENERATION/video_assets/`
- Movie File In TOPs con playlist por fase
- Select TOP controlado por `phase_selector`

---

### 2. GEOMETRÍA 3D ORGÁNICA (SOPs + Instancing)

**Concepto**: Complementar los shaders 2D con geometría volumétrica reactiva (raíces, cables, partículas orgánicas).

#### Propuesta técnica:

```
┌─ GEOMETRY LAYER (SOPs) ─────────────────────────────┐
│                                                      │
│  Grid SOP (base mesh)                               │
│    ↓                                                 │
│  Noise SOP ← Alpha (displacement amount)            │
│    ↓                                                 │
│  Point SOP (custom attribs: Cd, Alpha, pscale)      │
│    ↓                                                 │
│  Instance SOP (instanciar geometría orgánica)       │
│    ↓                                                 │
│  Render TOP (output)                                │
│                                                      │
└──────────────────────────────────────────────────────┘
        ↓
  Composite con GENERATION/shader_ritual
```

#### Geometrías sugeridas:
- **Raíces/Cables** (L-Systems modificados por Gamma)
- **Partículas** (Point Cloud con trails, moduladas por Jaw Clench)
- **Malla de Voronoi** (células orgánicas, escala por Alpha)

**Trade-off**: Más CPU/GPU usage. Requiere optimización.

---

### 3. MODO MULTICANAL EEG (Espacialización)

**Concepto**: Usar los 4 canales individuales del Muse 2 (TP9/AF7/AF8/TP10) para efectos espacializados.

#### Mapeo propuesto:

| Canal Muse | Posición en cabeza | Uso en TD |
|------------|-------------------|-----------|
| TP9 | Oído izquierdo | Control de luminosidad/color lado izquierdo |
| AF7 | Frente izquierda | Modulación de feedback L |
| AF8 | Frente derecha | Modulación de feedback R |
| TP10 | Oído derecho | Control de luminosidad/color lado derecho |

#### Implementación:

En `PROCESSING/`, crear 4 Select CHOPs:
```
select_TP9 → Channel Names: *TP9*
select_AF7 → Channel Names: *AF7*
select_AF8 → Channel Names: *AF8*
select_TP10 → Channel Names: *TP10*
```

En shader GLSL, agregar uniforms:
```glsl
uniform float uAlpha_L;  // AF7
uniform float uAlpha_R;  // AF8
uniform float uAlpha_TP9;
uniform float uAlpha_TP10;

// En main():
vec2 uv = gl_FragCoord.xy / uRes;
float sideMix = uv.x;  // 0.0 (left) → 1.0 (right)

float alphaBlended = mix(uAlpha_L, uAlpha_R, sideMix);
// Usar alphaBlended en lugar de uAlpha global
```

**Activar en py-v26**:
Editar línea 144:
```python
eeg_processing_mode = 'individual'  # Cambiar de 'average' a 'individual'
```

---

### 4. GRABACIÓN Y PLAYBACK DE PERFORMANCES

**Concepto**: Grabar sesiones de meditación/performance para análisis post-hoc o uso en redes sociales.

#### Opción A: Movie File Out TOP (Simple)

En `OUTPUT/`:
1. Crear **Movie File Out TOP**
2. Configuration:
   - TOP: `ref_final_comp`
   - Codec: H.264 (QuickTime) o HAP (edición)
   - Bitrate: 15-20 Mbps
   - Record: Manual trigger (keyboard)

**Limitación**: No graba datos OSC, solo video.

#### Opción B: Grabación completa (Video + OSC Data)

En `OUTPUT/`, crear sistema de logging:
1. **Movie File Out TOP** para video
2. **DAT Execute** + **Text DAT** para logging OSC:

```python
# DAT Execute conectado a oscin
def onValueChange(channel, sampleIndex, val, prev):
    # Log a CSV
    timestamp = absTime.frame
    dat = op('log_osc_data')
    dat.appendRow([timestamp, channel.name, val])
```

3. Sincronizar con **timecode** para post-producción

**Replay**: Crear script Python que lea CSV y envíe OSC a TD (simulación de sesión previa).

---

### 5. PRESETS DE CALIBRACIÓN POR SESIÓN

**Problema**: Cada sesión requiere nueva calibración (10 segundos). Los baselines varían por:
- Estado mental del día
- Posición del Muse en la cabeza
- Temperatura ambiente

**Solución propuesta**: Sistema de presets guardados.

#### Implementación:

En `PROCESSING/`, crear **Storage COMP** para presets:

```python
# Script Python
import json

def saveBaseline(preset_name):
    """Guarda valores de baseline actuales a JSON"""
    baseline = {
        'alpha_mu': op('../INPUT/oscin')['baseline_eeg_alpha_mu'].eval(),
        'alpha_sigma': op('../INPUT/oscin')['baseline_eeg_alpha_sigma'].eval(),
        # ... resto de bandas
        'acc_x_neutral': op('../INPUT/oscin')['baseline_acc_x_neutral'].eval(),
        # ...
        'timestamp': datetime.now().isoformat()
    }
    
    filepath = f"/path/to/presets/{preset_name}.json"
    with open(filepath, 'w') as f:
        json.dump(baseline, f, indent=2)
    
    print(f"✓ Baseline guardado: {preset_name}")

def loadBaseline(preset_name):
    """Carga preset y actualiza valores en TD"""
    filepath = f"/path/to/presets/{preset_name}.json"
    with open(filepath, 'r') as f:
        baseline = json.load(f)
    
    # Aplicar valores a Math CHOPs (ajustar From Range según baseline)
    # ...
    
    print(f"✓ Baseline cargado: {preset_name}")
```

**UI**: Crear botones en `CONTROL_UI` para Save/Load presets.

---

### 6. INTEGRACIÓN CON NOVATION LAUNCHPAD (MIDI Control)

**Concepto**: Usar Launchpad 8x8 para control táctil en vivo.

#### Mapeo propuesto (según arquitectura inicial):

```
┌───────────────── LAUNCHPAD 8x8 ──────────────────┐
│ [ESC-E] [ESC-K] [ESC-I] [ESC-A] ... (Escenarios) │
│ [FX-1]  [FX-2]  [FX-3]  [FX-4]  ... (Efectos)    │
│ [LUM-1] [LUM-2] [LUM-3] [LUM-4] ... (Luma Mattes)│
│ ...                                              │
│ [PARA]  [VOID]  [TRANCE][RETORNO] (Fases)        │
└──────────────────────────────────────────────────┘
```

#### Implementación en TD:

1. En `INPUT/`, crear **MIDI In CHOP**:
   - Device: Launchpad X / Mini
   - Mode: Raw MIDI

2. En `PROCESSING/`, crear **Select CHOP** por fila:
   - `select_launchpad_scenes` → Notes 0-7 (fila 1)
   - `select_launchpad_fx` → Notes 8-15 (fila 2)
   - `select_launchpad_phases` → Notes 56-59 (fila 8)

3. Crear **CHOP Execute DAT** para routing:

```python
def onValueChange(channel, sampleIndex, val, prev):
    if val == 0:  # Note Off
        return
    
    note = int(channel.name.replace('chan', ''))
    
    # Fases (notes 56-59 = teclas fila 8)
    if 56 <= note <= 59:
        phase = note - 56
        op('../PROCESSING/phase_selector').par.value0 = phase
        print(f"Fase cambiada: {['PARANOIA', 'VOID', 'TRANCE', 'RETORNO'][phase]}")
    
    # Efectos (notes 8-15)
    elif 8 <= note <= 15:
        toggleEffect(note - 8)
    
    # ... resto de mappings
```

**Feedback visual**: Enviar colores a Launchpad según fase activa (requiere MIDI Out CHOP).

---

### 7. ANÁLISIS POST-PERFORMANCE (Data Visualization)

**Concepto**: Visualizar trayectorias de bioseñales después de la sesión.

#### Herramientas:
- Python + Matplotlib (leer CSVs generados por py-v26)
- TouchDesigner CHOP Graph (tiempo real)
- Integración con Jupyter Notebooks

#### Métricas interesantes:
- Tiempo en cada fase ritual
- Correlación Alpha vs. Jaw Clench (calma vs. tensión)
- Transiciones entre estados mentales
- Temperatura ambiente vs. BPM

**Visualización propuesta**: Timeline horizontal con:
- Bandas EEG como waveforms superpuestas
- Marcadores de cambio de fase
- Overlays de eventos (glitches, feedback spikes)

---

## ⚙️ OPTIMIZACIÓN DE PERFORMANCE

### CPU/GPU Bottlenecks típicos:

1. **GLSL Shader con FBM loops** (5 iteraciones)
   - Solución: Reducir a 3 iteraciones o usar Noise TOP pre-calculado
   
2. **Feedback TOP con alta resolución**
   - Solución: Target Resolution a 50% del shader principal

3. **OSC recepción sin throttle**
   - py-v26 envía a 10Hz por defecto (configurable en `UPDATE_HZ`)
   - TD puede manejar hasta 60Hz sin problemas

4. **Compositing múltiple sin cache**
   - Usar **Cache TOP** antes de Composite pesados

### Configuración TD para Live Performance:

```
Preferences → Performance:
- Frame Rate Limit: 60 FPS
- Cook Rate: 60 FPS
- CPU Memory Cache: 2048 MB
- GPU Memory Cache: 4096 MB
- Enable GPU Direct: ON (si tienes GPU dedicada)
```

---

## 🔒 CONSIDERACIONES DE SEGURIDAD Y ESTABILIDAD

### Fail-Safes recomendados:

1. **Fallback visual sin OSC**:
   - Si OSC disconnects, el shader debe seguir funcionando con valores default
   - Implementar con **Null CHOP** + **Lag CHOP** (smooth decay)

2. **Limitación de Feedback**:
   - Jaw Clench máximo 40% (ya implementado)
   - Timer de seguridad: si feedback > 30% por > 10 segundos, reducir a 20%

3. **Validación de valores OSC**:
   - En py-v26, todos los valores se validan (isnan(), clamp)
   - En TD, usar **Limit CHOP** para hard clipping

4. **Backup de Ableton Link**:
   - Si Link disconnects, usar BPM manual desde `PROCESSING/phase_selector`

---

## 📚 RECURSOS ADICIONALES

### Tutoriales recomendados:
- [TouchDesigner 101](https://learn.derivative.ca/) — Fundamentals
- [The Book of Shaders](https://thebookofshaders.com/) — GLSL tutorial interactivo
- [Noise Functions](https://www.shadertoy.com/results?query=noise) — Shadertoy examples

### Comunidad:
- [TouchDesigner Forum](https://forum.derivative.ca/)
- [TD Discord](https://discord.gg/touchdesigner)
- [r/TouchDesigner](https://reddit.com/r/TouchDesigner)

### Hardware recomendado:
- **GPU**: NVIDIA GTX 1660+ o AMD RX 5700+ (para 1080p60)
- **CPU**: Intel i7/i9 o AMD Ryzen 7/9 (para OSC + Processing)
- **RAM**: 16 GB mínimo (32 GB recomendado para grabación)

---

## 🎭 FILOSOFÍA DEL RITUAL ENGINE

Del Soul Prompt:
> "El relicario sostiene el pulso. Respiramos con la vegetación. El sistema agradece."

Este motor no es una visualización pasiva — es un **espejo activo** de tu estado mental y el entorno vivo que te rodea. Cada sesión es única, irrepetible, y sagrada.

### Principios de diseño:
1. **Respeto por lo vivo** — Las plantas y tu cuerpo guían el sistema, no al revés
2. **Contención vs. Visceral** — Balance constante entre orden y caos
3. **Traducción simbiótica** — Tecnología como puente, no como reemplazo
4. **Ritualización del proceso** — Cada calibración es una intención, cada fase es una etapa

---

**v1.0 — Marzo 2026**  
*El Sistema evoluciona contigo.*  
🧬🌿⚡
