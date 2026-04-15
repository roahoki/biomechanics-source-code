# OSC ROUTING MAP — BIOMECHANICS py-v26 ↔ TouchDesigner

**Tabla completa de mensajes OSC enviados por py-v26-multichannel.py**

---

## 📡 FORMATO GENERAL

```
Namespace: /biomechanics/{nodo}/{sensor}/{métrica}
Puerto: 5002 (UDP)
IP: 127.0.0.1 (localhost)
Rate: ~10Hz (configurable en Python)
```

---

## 🧠 NODO MENTE (Muse 2)

### Bandas EEG — Modo Promedio
| Ruta OSC | Rango | Descripción | Uso en TD |
|----------|-------|-------------|-----------|
| `/biomechanics/mind/delta` | 0.0 - 3.0 | Ondas Delta (0.5-4 Hz), sueño profundo | Z-Score normalizado |
| `/biomechanics/mind/theta` | 0.0 - 3.0 | Ondas Theta (4-8 Hz), meditación | Z-Score normalizado |
| `/biomechanics/mind/alpha` | 0.0 - 3.0 | **Ondas Alpha (8-13 Hz), calma activa** | **→ Control primario (Luma/Opacity)** |
| `/biomechanics/mind/beta` | 0.0 - 3.0 | Ondas Beta (13-30 Hz), concentración | Z-Score normalizado |
| `/biomechanics/mind/gamma` | 0.0 - 3.0 | **Ondas Gamma (30-45 Hz), picos de concentración** | **→ Glitch trigger (threshold 0.75)** |

**Z-Score**: Los valores son desviaciones estándar respecto al baseline. `0.0` = neutral, `1.0` = 1 sigma sobre el promedio, `3.0` = valor muy alto.

### Bandas EEG — Modo Multicanal (4 canales)
Solo si `eeg_processing_mode = 'individual'` en py-v26:

| Ruta OSC | Canal Muse | Descripción |
|----------|------------|-------------|
| `/biomechanics/mind/TP9/{banda}/env` | Oído izquierdo posterior | Envelope (magnitud) |
| `/biomechanics/mind/AF7/{banda}/env` | Frente izquierda | Envelope |
| `/biomechanics/mind/AF8/{banda}/env` | Frente derecha | Envelope |
| `/biomechanics/mind/TP10/{banda}/env` | Oído derecho posterior | Envelope |

`{banda}` puede ser: `delta`, `theta`, `alpha`, `beta`, `gamma`

**Uso avanzado**: Mapear canales individuales a efectos espacializados (ej: AF7/AF8 controlan stereo L/R).

### Acelerómetro (posición de cabeza)
| Ruta OSC | Rango | Descripción | Uso en TD |
|----------|-------|-------------|-----------|
| `/biomechanics/mind/acc_x` | 0-127 | Aceleración eje X | MIDI CC 20 (normalizado) |
| `/biomechanics/mind/acc_y` | 0-127 | Aceleración eje Y | MIDI CC 21 |
| `/biomechanics/mind/acc_z` | 0-127 | Aceleración eje Z (vertical) | MIDI CC 22 |

**Nota**: Los valores raw del Muse están en rango ~-2.0 a +2.0 g. py-v26 los normaliza a 0-127 (MIDI-compatible).

### Giroscopio (rotación de cabeza)
| Ruta OSC | Rango | Descripción | Uso en TD |
|----------|-------|-------------|-----------|
| `/biomechanics/mind/gyro_x` | -1.0 - +1.0 | Rotación pitch (cabeceo) | **→ Feedback displacement Y** |
| `/biomechanics/mind/gyro_y` | -1.0 - +1.0 | Rotación yaw (girar cabeza) | **→ Feedback displacement X** |
| `/biomechanics/mind/gyro_z` | -1.0 - +1.0 | Rotación roll (inclinar cabeza) | Disponible para mapeo |

**Uso ritual**: Movimientos sutiles de cabeza modulan el feedback sin ser intrusivos.

### Jaw Clench (tensión mandibular)
| Ruta OSC | Rango | Descripción | Uso en TD |
|----------|-------|-------------|-----------|
| `/biomechanics/mind/jaw_clench` | 0.0 - 1.0 | 0=relajado, 1=tenso | **→ Feedback amount (0-40%)** |

**Uso ritual**: En fase PARANOIA, apretar mandíbula aumenta feedback (distorsión). En VOID, debe estar relajado.

### PPG (Photoplethysmography — pulso cardíaco)
| Ruta OSC | Rango | Descripción | Uso en TD |
|----------|-------|-------------|-----------|
| `/biomechanics/mind/ppg_raw` | variable | Timestamp/amplitud fotopletismográfica | Raw data (experimental) |
| `/biomechanics/mind/ppg_bpm` | 40-200 | BPM estimado | *Disponible para timing* |
| `/biomechanics/mind/ppg_hrv` | 0.0-1.0 | Heart Rate Variability (normalizado) | *Disponible para modulación* |

**Estado**: Experimental. La detección de BPM desde PPG en py-v26 es básica. Usar con precaución.

---

## 🌿 NODO NATURALEZA (ESP32 + Sensores de Planta)

### Sensores de Planta
| Ruta OSC | Rango | Descripción | Uso en TD |
|----------|-------|-------------|-----------|
| `/biomechanics/nature/plant1` | 0-127 | Sensor capacitivo planta 1 | MIDI CC 40 (disponible) |
| `/biomechanics/nature/plant2` | 0-127 | Sensor capacitivo planta 2 | MIDI CC 41 (disponible) |
| `/biomechanics/nature/conductivity` | variable | Conductividad del sustrato (µS) | *Sin mapeo actual* |
| `/biomechanics/nature/capacitive` | 0-1023 | Capacitancia raw (ADC) | *Sin mapeo actual* |

**Nota**: Estos sensores están disponibles si tienes el ESP32 configurado. Ver `/ESP32-base/` para setup.

### Temperatura y Humedad
| Ruta OSC | Rango | Descripción | Uso en TD |
|----------|-------|-------------|-----------|
| `/biomechanics/nature/temp` | 22.0 - 32.0 | Temperatura ambiente (°C) | **→ Speed control del shader (0.5x - 2.0x)** |
| `/biomechanics/nature/humidity` | 0-100 | Humedad relativa (%) | MIDI CC 44 (disponible) |

**Uso ritual**: Temperatura baja (22°C) → animación lenta, hipnótica (TRANCE). Temperatura alta (32°C) → animación acelerada (PARANOIA).

---

## ⚡ NODO PULSO (Ableton Link + BPM)

| Ruta OSC | Rango | Descripción | Uso en TD |
|----------|-------|-------------|-----------|
| `/biomechanics/pulse/bpm` | 60-180 | BPM estimado (si no hay Link) | Merge con Ableton Link |

**Prioridad**: Si Ableton Link está activo en TD, se usa su BPM. Si no, se usa el valor de py-v26 (derivado de PPG o manual).

---

## 📊 BASELINE (Valores de Calibración)

Enviados una sola vez después de la calibración inicial (10 segundos por defecto).

### Baseline EEG
| Ruta OSC | Descripción |
|----------|-------------|
| `/biomechanics/baseline/eeg/delta/mu` | Media del baseline |
| `/biomechanics/baseline/eeg/delta/sigma` | Desviación estándar |
| `/biomechanics/baseline/eeg/delta/min` | Valor mínimo registrado |
| `/biomechanics/baseline/eeg/delta/max` | Valor máximo registrado |

Repetir para: `theta`, `alpha`, `beta`, `gamma`.

### Baseline Acelerómetro
| Ruta OSC | Descripción |
|----------|-------------|
| `/biomechanics/baseline/acc/x/neutral` | Posición neutra (cabeza centrada) |
| `/biomechanics/baseline/acc/x/min` | Mínimo rango de movimiento |
| `/biomechanics/baseline/acc/x/max` | Máximo rango de movimiento |
| `/biomechanics/baseline/acc/x/sigma` | Desviación estándar |

Repetir para `y`, `z`.

**Uso en TD**: Estos valores se pueden usar para:
1. Logging/debugging (mostrar en Text TOP)
2. Normalización secundaria si es necesario
3. Análisis post-performance

**No se usan en tiempo real** — solo para referencia.

---

## 🎚️ MIDI CC (Paralelo a OSC)

py-v26 también envía datos como MIDI CC (desactivado por defecto, se rutea externamente a Ableton/TD).

| Señal | CC # | Canal MIDI | Descripción |
|-------|------|-----------|-------------|
| Delta | 17 | 0 | EEG Delta |
| Theta | 16 | 0 | EEG Theta |
| Alpha | 14 | 0 | EEG Alpha |
| Beta | 15 | 0 | EEG Beta |
| Gamma | 18 | 0 | EEG Gamma |
| Acc X | 20 | 0 | Aceleración X |
| Acc Y | 21 | 0 | Aceleración Y |
| Acc Z | 22 | 0 | Aceleración Z |
| Plant 1 | 40 | 0 | Sensor planta 1 |
| Plant 2 | 41 | 1 | Sensor planta 2 |
| Myoware | 42 | 2 | Sensor muscular (opcional) |
| Distance | 43 | 3 | Sensor distancia (opcional) |
| Humidity | 44 | 4 | Humedad |
| Temp | 45 | 5 | Temperatura |

**Nota**: En TD, puedes usar **MIDI In CHOP** para recibir estos CC además del OSC.

---

## 🔧 CONFIGURACIÓN EN TD

### OSCIn CHOP Parameters
```
Protocol: UDP
Network Port: 5002
Network Address: 127.0.0.1
Mode: All Messages (para recibir todo sin filtros)
Auto Start: ON
```

### Select CHOP para filtrar por namespace

**Ejemplo — Solo señales de MIND:**
```
CHOP: oscin_biomechanics
Channel Names: *mind*
```

**Ejemplo — Solo Alpha:**
```
Channel Names: *alpha*
```

**Wildcard patterns**:
- `*` = cualquier cosa
- `?` = un carácter
- `[abc]` = a, b, o c

### Math CHOP para normalización

**Ejemplo — Alpha (Z-Score 0-3 → 0-1):**
```
CHOP: select_MIND
Channel: *alpha  (o nombre específico)
Combine CHOPs: Off
From Range: 0 to 3
To Range: 0 to 1
```

---

## 📈 LATENCIA Y PERFORMANCE

### Latencia típica end-to-end:
- **Muse → Mind Monitor/Muse Direct**: ~20-30ms (Bluetooth)
- **App → py-v26 (OSC receive)**: ~5-10ms
- **py-v26 processing (EEG windowing)**: ~200ms (ventana de 2 segundos con step de 1 segundo)
- **OSC send (py-v26 → TD)**: <5ms (localhost)
- **TD processing + render**: 16-33ms (60-30 fps)

**Total**: ~250-300ms de latencia perceptible desde cambio mental hasta cambio visual.

### Optimización para Live Performance:

1. **Reducir ventana EEG en py-v26**:
   - Editar `WIN_S` en línea 545: `WIN_S=2` → `WIN_S=1` (ventana de 1 segundo)
   - Trade-off: Menos precisión espectral, más reactividad

2. **Aumentar UPDATE_HZ**:
   - Línea 548: `UPDATE_HZ=10.0` → `UPDATE_HZ=20.0` (20 actualizaciones/seg)
   - Trade-off: Más CPU usage

3. **TD Resolution**:
   - Usar 1280x720 en lugar de 1920x1080 para shaders pesados
   - Considerar **Adaptive Degradation** en TD (Preferences)

4. **Feedback TOP optimization**:
   - Reducir `Target Resolution` a 50% del shader
   - Limitar `Feedback` amount a 30% máximo

---

## 🐛 DEBUGGING OSC en TD

### Ver todos los channels recibidos:

1. Crear **Info DAT**
2. Parameter `Operator`: `oscin_biomechanics`
3. El DAT mostrará:
   - Nombres de channels
   - Valores actuales
   - Rangos (min/max detected)

### Ver valores en tiempo real (Textport):

Presiona **Alt+T** (Cmd+T en Mac) para abrir Textport.

Comando:
```python
print(op('oscin_biomechanics').chans())
```

Ver valor específico:
```python
print(op('oscin_biomechanics')['biomechanics_mind_alpha'].eval())
```

### Monitor channel específico en tiempo real (CHOP Execute DAT):

Crear **DAT Execute** conectado a un CHOP:

```python
def onValueChange(channel, sampleIndex, val, prev):
    if channel.name == 'biomechanics_mind_alpha':
        print(f"Alpha: {val:.3f}")
```

---

## 🔗 REFERENCIAS

- **py-v26 código fuente**: `/Procesador-osc/py-v26-multichannel.py`
- **Soul Prompt completo**: `/biomechanics-system/BIOMECHANICS_SOUL_PROMPT.md`
- **TouchDesigner OSC docs**: https://docs.derivative.ca/OSC_In_CHOP
- **Muse 2 OSC spec**: Variable según app (Mind Monitor, Muse Direct, BrainFlow)

---

**v1.0 — Marzo 2026**  
*Tabla de traducción entre mente, planta y máquina.*  
🧬🌿⚡
