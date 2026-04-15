# MANUAL DE SETUP — BIOMECHANICS RITUAL ENGINE

**Guía paso a paso para construir manualmente la red de TouchDesigner**

---

## ⏱️ TIEMPO ESTIMADO: 30-45 minutos

---

## 📋 ANTES DE EMPEZAR

### Verifica que tienes:
- [ ] TouchDesigner instalado (2023.11760+)
- [ ] py-v26-multichannel.py funcionando (envía datos a puerto 5002)
- [ ] Muse 2 conectado y transmitiendo
- [ ] (Opcional) Ableton Live con Link activado

### Tip de organización:
- Usa **Base COMPs** para organizar layers (Input, Processing, Generation, etc.)
- Nombra nodos con prefijos claros: `oscin_`, `select_`, `math_`, `null_`
- Usa colores para identificar layers (Rojo=Input, Azul=Processing, etc.)

---

## 🏗️ PASO 1: CREAR ESTRUCTURA BASE (5 min)

### 1.1 Crear Base COMPs para cada layer

Presiona **Tab** → escribe `base` → Enter para crear Base COMP.

Crea los siguientes Base COMPs en `/project1` (root):

| nombre | Posición X,Y | Color RGB |
|--------|-------------|-----------|
| `INPUT` | 0, 0 | 0.8, 0.2, 0.2 (Rojo) |
| `PROCESSING` | 400, 0 | 0.2, 0.2, 0.8 (Azul) |
| `GENERATION` | 800, 0 | 0.5, 0.2, 0.8 (Púrpura) |
| `COMPOSITION` | 1200, 0 | 0.8, 0.5, 0.2 (Naranja) |
| `OUTPUT` | 1600, 0 | 0.2, 0.8, 0.2 (Verde) |

Para cambiar color:
- Click derecho en el nodo → `Color` → elegir color personalizado

---

## 📡 PASO 2: LAYER INPUT — OSC y Ableton Link (10 min)

### 2.1 Entra al Base COMP `INPUT`

Doble-click en `INPUT` para entrar a su network interna.

### 2.2 Crear OSCIn CHOP

1. **Tab** → `oscin` → Enter
2. Renombrar a `oscin_biomechanics`
3. Configurar parámetros:
   - **Protocol**: UDP
   - **Network Port**: `5002`
   - **Network Address**: `127.0.0.1`
   - **Auto Start**: ON
4. Posición: `(0, 0)`

**Verificación**: Si py-v26 está corriendo, deberías ver channels aparecer en el Info DAT del OSCIn.

### 2.3 Crear Ableton Link CHOP

1. **Tab** → `abletonlink` → Enter
2. Renombrar a `ableton_link`
3. Configurar:
   - **Active**: ON (solo si tienes Ableton)
   - **Quantum**: 4 (para 4/4)
4. Posición: `(200, 0)`

### 2.4 Crear Select CHOPs para organizar señales

Crea 4 **Select CHOPs** (Tab → `select` → Enter):

#### a) `select_MIND` — Señales del Muse (EEG, Gyro, Jaw)
- **CHOP**: `oscin_biomechanics`
- **Channel Names**: `*mind*` (captura todos los channels que contengan "mind")
- Posición: `(0, -100)`

#### b) `select_NATURE` — Sensores de planta y temperatura
- **CHOP**: `oscin_biomechanics`
- **Channel Names**: `*nature*`
- Posición: `(100, -100)`

#### c) `select_BASELINE` — Baselines de calibración
- **CHOP**: `oscin_biomechanics`
- **Channel Names**: `*baseline*`
- Posición: `(200, -100)`

#### d) `merge_PULSE` — Merge de BPM + Link
- Crear **Merge CHOP** (Tab → `merge`)
- **CHOP 0**: `oscin_biomechanics`
- **CHOP 1**: `ableton_link`
- Posición: `(300, -100)`

### 2.5 Crear Null CHOPs de salida

Crea 4 **Null CHOPs** (Tab → `null` → Enter) y conecta:

| Nombre | CHOP Source | Posición Y |
|--------|-------------|-----------|
| `OUT_mind` | `select_MIND` | -200 |
| `OUT_nature` | `select_NATURE` | -200 |
| `OUT_baseline` | `select_BASELINE` | -200 |
| `OUT_pulse` | `merge_PULSE` | -200 |

**Tip**: Conectar = Drag del output del nodo fuente al parámetro `CHOP` del Null.

### 2.6 Salir de INPUT

Presiona **U** para subir un nivel y volver al root.

---

## 🧠 PASO 3: LAYER PROCESSING — Normalización y Control (10 min)

### 3.1 Entra al Base COMP `PROCESSING`

Doble-click en `PROCESSING`.

### 3.2 Crear referencias a INPUT

Crea 3 **Null CHOPs** para referenciar los outputs de INPUT:

| Nombre | CHOP (usar path relativo) | Posición |
|--------|---------------------------|----------|
| `ref_MIND` | `../INPUT/OUT_mind` | (0, 100) |
| `ref_NATURE` | `../INPUT/OUT_nature` | (100, 100) |
| `ref_PULSE` | `../INPUT/OUT_pulse` | (200, 100) |

**Truco**: Puedes drag & drop desde INPUT manteniendo **Alt** para crear referencias automáticas.

### 3.3 Normalizar Alpha (control primario)

1. Crear **Math CHOP** (Tab → `math`)
2. Renombrar a `normalize_alpha`
3. Configurar:
   - **CHOP**: `ref_MIND`
   - **Channel**: `*alpha` (o `biomechanics_mind_alpha` si es específico)
   - **Combine CHOPs**: Off
   - **From Range**: `0` to `3` (Z-Score típico)
   - **To Range**: `0` to `1`
4. Posición: `(0, 0)`

### 3.4 Normalizar Gamma (glitch trigger)

Igual que Alpha:
- Nombre: `normalize_gamma`
- Channel: `*gamma`
- From Range: `0` to `3`
- To Range: `0` to `1`
- Posición: `(100, 0)`

### 3.5 Normalizar Temperatura → Speed

- Nombre: `normalize_temp`
- CHOP: `ref_NATURE`
- Channel: `*temp`
- From Range: `22` to `32` (rango del sistema)
- To Range: `0.5` to `2.0` (speed multiplier)
- Posición: `(200, 0)`

### 3.6 Jaw Clench → Feedback Amount

- Nombre: `jaw_to_feedback`
- CHOP: `ref_MIND`
- Channel: `*jaw*`
- From Range: `0` to `1`
- To Range: `0` to `0.4` (max 40% feedback según arquitectura)
- Posición: `(300, 0)`

### 3.7 Select Gyro (para feedback displacement)

- Crear **Select CHOP**
- Nombre: `select_gyro`
- CHOP: `ref_MIND`
- Channel Names: `*gyro*`
- Posición: `(400, 0)`

### 3.8 Phase Selector (control de fase ritual)

1. Crear **Constant CHOP** (Tab → `constant`)
2. Renombrar a `phase_selector`
3. Configurar:
   - **# Channels**: 1
   - **Name0**: `phase`
   - **Value0**: `1` (inicio en VOID)
4. Posición: `(0, -100)`

**Control manual**: Cambiar `Value0` entre 0-3 para cambiar fase.

**Control por teclado** (avanzado):
- Crear **Keyboard In CHOP** (Tab → `keyboardin`)
- Nombre: `keyboard_phase`
- Usar **Select CHOP** para filtrar teclas 1-4
- Mapear a `phase_selector/Value0` con scripts

### 3.9 Crear Null CHOPs de salida

Crea Nulls para cada output:

| Nombre | Source | Posición Y |
|--------|--------|-----------|
| `OUT_alpha` | `normalize_alpha` | -200 |
| `OUT_gamma` | `normalize_gamma` | -200 |
| `OUT_temp_speed` | `normalize_temp` | -200 |
| `OUT_jaw_feedback` | `jaw_to_feedback` | -200 |
| `OUT_gyro` | `select_gyro` | -200 |
| `OUT_phase` | `phase_selector` | -300 |

### 3.10 Salir de PROCESSING

Presiona **U**.

---

## 🌿 PASO 4: LAYER GENERATION — Shader Ritual (10 min)

### 4.1 Entra al Base COMP `GENERATION`

Doble-click en `GENERATION`.

### 4.2 Crear referencias a PROCESSING

Crea 4 Null CHOPs:

| Nombre | CHOP | Posición |
|--------|------|----------|
| `ref_alpha` | `../PROCESSING/OUT_alpha` | (0, 200) |
| `ref_gamma` | `../PROCESSING/OUT_gamma` | (100, 200) |
| `ref_temp_speed` | `../PROCESSING/OUT_temp_speed` | (200, 200) |
| `ref_phase` | `../PROCESSING/OUT_phase` | (300, 200) |

### 4.3 Crear Noise Orgánico base

1. **Noise TOP** (Tab → `noise`)
2. Renombrar a `noise_organic`
3. Configurar:
   - **Resolution**: `1920x1080` (o tu resolución target)
   - **Type**: `Perlin`
   - **Period**: `4.0`
   - **Amplitude**: `1.0`
   - **Translate X** (Expression): `absTime.seconds * 0.1`
   - **Translate Y** (Expression): `absTime.seconds * 0.15`
4. Posición: `(0, 0)`

**Tip para expressions**: Click derecho en el parámetro → `Expression` → ingresar código.

### 4.4 Crear Ramp (Gradiente de paleta)

1. **Ramp TOP** (Tab → `ramp`)
2. Renombrar a `ramp_base`
3. Configurar:
   - **Resolution**: `1920x1080`
   - **Type**: `Linear`
   - **Angle**: `45`
   - **Color Keys**:
     - Key 0 (Tierra): RGB `0.545, 0.451, 0.333`
     - Key 1 (Moho): RGB `0.227, 0.302, 0.227`
4. Posición: `(200, 0)`

### 4.5 Composite: Noise × Ramp

1. **Composite TOP** (Tab → `composite`)
2. Renombrar a `comp_base_organic`
3. Configurar:
   - **Operation**: `Multiply`
   - **TOP**: `noise_organic`
   - **TOP 2**: `ramp_base`
4. Posición: `(100, -100)`

### 4.6 GLSL Shader — Ritual (⭐ Core visual)

1. **GLSL TOP** (Tab → `glsl`)
2. Renombrar a `shader_ritual`
3. Configurar:
   - **Resolution**: `1920x1080`
   - **TOP**: `comp_base_organic`
4. Posición: `(100, -250)`

#### Copiar shader code:

Abre el archivo `shaders/ritual_shader.glsl` que creamos.

En TD:
- GLSL TOP → Parameter `Pixel Shader` → Click en el ícono de archivo (folder) → `Edit shader`
- Se abrirá un editor de texto
- Copia y pega TODO el contenido de `ritual_shader.glsl`
- Guarda (Ctrl+S)

#### Conectar Uniforms (IMPORTANTE):

En el GLSL TOP, ve a la pestaña **Uniforms**:

| Uniform Name | Type | Value/Channel | Descripción |
|--------------|------|---------------|-------------|
| `uAlpha` | float | `ref_alpha` | Alpha channel del CHOP |
| `uGamma` | float | `ref_gamma` | Gamma channel |
| `uPhase` | float | `ref_phase` | Phase channel |
| `uTime` | float | Expression: `absTime.seconds` | Tiempo global |
| `uRes` | vec2 | Expression: `me.width, me.height` | Resolución |
| `sOrganic` | TOP | `comp_base_organic` | Textura input |

**Cómo conectar un CHOP a un uniform:**
1. Click en el campo del uniform
2. Drag & Drop el CHOP o escribir la ruta (ej: `op('ref_alpha')['alpha']`)

**Expresiones**:
- Click derecho → `Expression` → ingresar código

### 4.7 Crear Null TOP de salida

- **Null TOP** (Tab → `null`)
- Nombre: `OUT_shader_ritual`
- TOP: `shader_ritual`
- Posición: `(100, -400)`

### 4.8 Salir de GENERATION

Presiona **U**.

---

## 🔮 PASO 5: LAYER COMPOSITION — Feedback + Post-FX (10 min)

### 5.1 Entra al Base COMP `COMPOSITION`

Doble-click en `COMPOSITION`.

### 5.2 Crear referencias

| Nombre | Source | Tipo | Posición |
|--------|--------|------|----------|
| `ref_shader` | `../GENERATION/OUT_shader_ritual` | Null TOP | (0, 100) |
| `ref_jaw_feedback` | `../PROCESSING/OUT_jaw_feedback` | Null CHOP | (100, 100) |
| `ref_gyro` | `../PROCESSING/OUT_gyro` | Null CHOP | (200, 100) |

### 5.3 Feedback TOP (control ritual)

1. **Feedback TOP** (Tab → `feedback`)
2. Renombrar a `feedback_ritual`
3. Configurar:
   - **Target Operator**: `ref_shader`
   - **Feedback Operator**: `me` (self-feedback)
   - **Feedback** (Expression): `op('ref_jaw_feedback')['jaw_to_feedback']`
   - **Translate X** (Expression): `op('ref_gyro')['*gyro_x*'] * 0.05`
   - **Translate Y** (Expression): `op('ref_gyro')['*gyro_y*'] * 0.05`
4. Posición: `(0, 0)`

**Nota sobre expressions**: Ajusta los nombres de channels (`*gyro_x*`) según lo que veas en el Info DAT del select_gyro.

### 5.4 Composite: Shader + Feedback

1. **Composite TOP**
2. Nombre: `comp_shader_feedback`
3. Configurar:
   - **Operation**: `Add`
   - **TOP**: `ref_shader`
   - **TOP 2**: `feedback_ritual`
4. Posición: `(0, -100)`

### 5.5 Post-FX: Bloom

1. **Blur TOP** (Tab → `blur`)
2. Nombre: `bloom_subtle`
3. Configurar:
   - **TOP**: `comp_shader_feedback`
   - **Filter Type**: `Gaussian`
   - **Filter Width**: `5`
4. Posición: `(0, -200)`

### 5.6 Post-FX: Edge Detect (opcional, para Paranoia)

1. **Edge TOP** (Tab → `edge`)
2. Nombre: `edge_detect`
3. Configurar:
   - **TOP**: `comp_shader_feedback`
   - **Filter Type**: `Sobel`
4. Posición: `(100, -200)`

### 5.7 Composite Final

1. **Composite TOP**
2. Nombre: `comp_post_fx`
3. Configurar:
   - **Operation**: `Screen` o `Add`
   - **TOP**: `comp_shader_feedback`
   - **TOP 2**: `bloom_subtle`
   - **Opacity 2**: `0.2` (sutil)
4. Posición: `(50, -300)`

### 5.8 Null TOP salida

- Nombre: `OUT_final_comp`
- TOP: `comp_post_fx`
- Posición: `(50, -400)`

### 5.9 Salir de COMPOSITION

Presiona **U**.

---

## 📺 PASO 6: LAYER OUTPUT — Proyección final (5 min)

### 6.1 Entra al Base COMP `OUTPUT`

Doble-click en `OUTPUT`.

### 6.2 Crear referencia a composición final

- **Null TOP**
- Nombre: `ref_final_comp`
- TOP: `../COMPOSITION/OUT_final_comp`
- Posición: `(0, 0)`

### 6.3 OUT TOP para proyección

1. **Out TOP** (Tab → `out`)
2. Nombre: `OUT_proyeccion`
3. Configurar:
   - **TOP**: `ref_final_comp`
4. Posición: `(0, -100)`

**Activar Preview**: Click derecho en el OUT TOP → `Viewer` → `Active`

Esto mostrará el resultado final en pantalla completa (presiona **F1** para toggle fullscreen).

### 6.4 Text TOP para overlays (opcional)

1. **Text TOP**
2. Nombre: `text_overlay_metrics`
3. Configurar:
   - **Font Size X/Y**: `20`
   - **Font Color**: `1.0, 1.0, 1.0` (blanco)
   - **Font Alpha**: `0.8`
   - **Text**: Ver ejemplo abajo
4. Posición: `(200, 0)`

**Ejemplo de texto** (puedes usar expressions para datos dinámicos):
```
BIOMECHANICS — RITUAL ENGINE
Phase: VOID | Alpha: 0.45 | Temp: 24°C
```

Para datos dinámicos, usa **Text DAT** + scripts Python + **DAT Execute** para actualizar.

### 6.5 Info DAT de debug

1. **Info DAT** (Tab → `info`)
2. Nombre: `info_osc_channels`
3. Configurar:
   - **Operator**: `../INPUT/oscin_biomechanics`
4. Posición: `(0, -200)`

Ver este DAT para debugging de channels OSC.

### 6.6 Salir de OUTPUT

Presiona **U**.

---

## ✅ PASO 7: VERIFICACIÓN Y TEST (5 min)

### 7.1 Verificar conexiones

En el root (`/project1`), deberías ver tus 5 Base COMPs:
- INPUT → PROCESSING → GENERATION → COMPOSITION → OUTPUT

### 7.2 Iniciar py-v26-multichannel.py

En terminal:
```bash
cd /Users/tomas/Documents/GitHub/biomechanics-source-code/Procesador-osc
python3 py-v26-multichannel.py
```

Selecciona opción **1** (Solo Sensor Cerebral).

### 7.3 Verificar recepción OSC

En TD:
1. Navega a `INPUT/oscin_biomechanics`
2. Abre el Info DAT (click derecho → `Info...` o usa `OUTPUT/info_osc_channels`)
3. Deberías ver channels: `biomechanics_mind_alpha`, `biomechanics_mind_gamma`, etc.

### 7.4 Cambiar fase ritual

En TD:
1. Navega a `PROCESSING/phase_selector`
2. Cambia el valor del parámetro `Value0`:
   - `0` = PARANOIA
   - `1` = VOID
   - `2` = TRANCE
   - `3` = RETORNO
3. Observa los cambios visuales en `OUTPUT/OUT_proyeccion`

### 7.5 Test de bioseñales

Si Muse está transmitiendo:
- **Alpha** alto (calma) → Visual más limpio/translúcido
- **Gamma** alto (concentración) → Glitches horizontales
- **Jaw Clench** → Aumenta feedback (prueba apretar mandíbula)
- **Gyro** → Desplaza el feedback (mueve la cabeza)

---

## 🎛️ CONTROLES AVANZADOS

### Cambio de fase por teclado

#### Método simple (binding directo):
1. En `PROCESSING/phase_selector`
2. Click derecho en `Value0` → `Export Parameter`
3. En el popup, selecciona un componente de binding (ej: `Keyboard In CHOP`)

#### Método avanzado (script):
Crear un **CHOP Execute DAT** conectado a un **Keyboard In CHOP**:

```python
# En CHOP Execute DAT:
def onValueChange(channel, sampleIndex, val, prev):
    if channel.name == '1' and val == 1:
        op('phase_selector').par.value0 = 0
    elif channel.name == '2' and val == 1:
        op('phase_selector').par.value0 = 1
    elif channel.name == '3' and val == 1:
        op('phase_selector').par.value0 = 2
    elif channel.name == '4' and val == 1:
        op('phase_selector').par.value0 = 3
```

### Ableton Link sync

1. Abre Ableton Live
2. Preferences → Link/Tempo/MIDI → Activar **Link**
3. En TD: `INPUT/ableton_link` → Parameter `Active` = ON
4. Verifica sync: el BPM de TD debe coincidir con Ableton

---

## 🐛 TROUBLESHOOTING

### No veo nada en OUTPUT
- Verifica que `shader_ritual` tenga el código GLSL correctamente pegado
- Si el shader da error, revisa el **Info DAT** del GLSL TOP
- Asegúrate de que `comp_base_organic` tenga imagen (preview con **P**)

### OSC no recibe datos
- Verifica puerto en `INPUT/oscin_biomechanics` (debe ser 5002)
- Firewall: permitir Python y TouchDesigner en puerto 5002
- Verifica que py-v26 esté corriendo y sin errores

### Feedback no funciona
- Verifica expressions en `COMPOSITION/feedback_ritual`
- Los nombres de channels deben coincidir con lo que envía py-v26
- Usa el **Info DAT** para ver nombres exactos de channels

### Performance bajo
- Reducir resolución: todos los TOPs a 1280x720
- Desactivar bloom y edge detect temporalmente
- Simplificar shader (quitar FBM loops)

---

## 💾 GUARDAR EL PROYECTO

1. **File** → **Save As...**
2. Nombre sugerido: `biomechanics_ritual_engine_v1.toe`
3. Guardar en: `/Users/tomas/Documents/GitHub/biomechanics-source-code/Visualizador-osc/TD-Ritual-Engine/`

---

## 🚀 PRÓXIMOS PASOS

- [ ] Agregar control MIDI (Launchpad para cambio de fase)
- [ ] Implementar grabación de performance (Movie File Out TOP)
- [ ] Crear presets de calibración por sesión
- [ ] Expandir shader con más efectos específicos por escenario (A-N)
- [ ] Integrar sensores ESP32 (naturaleza) para modulación avanzada

---

## 📚 RECURSOS

- [TouchDesigner Documentation](https://docs.derivative.ca/)
- [GLSL Tutorial](https://thebookofshaders.com/)
- Soul Prompt completo: `/biomechanics-system/BIOMECHANICS_SOUL_PROMPT.md`
- Arquitectura OSC: Ver `README.md` sección "Tabla de Ruteo OSC"

---

**v1.0 — Marzo 2026**  
*El Sistema Vivo respira contigo.*  
🧬🌿⚡
