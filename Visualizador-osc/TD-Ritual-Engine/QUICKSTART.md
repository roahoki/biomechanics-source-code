# QUICKSTART — BIOMECHANICS RITUAL ENGINE

**Guía de inicio rápido (5 minutos)**

---

## ⚡ INICIO RÁPIDO

### 1. Iniciar py-v26 (Terminal)
```bash
cd /Users/tomas/Documents/GitHub/biomechanics-source-code/Procesador-osc
python3 py-v26-multichannel.py
```
- Selecciona: **1** (Solo Sensor Cerebral)
- Mantén Muse 2 puesto y activo

### 2. Abrir TouchDesigner
- File → Open → `biomechanics_ritual_engine_v1.toe`
- O construir manualmente: Ver [`MANUAL_SETUP.md`](MANUAL_SETUP.md)

### 3. Verificar OSC
- Navega a: `INPUT/oscin_biomechanics`
- Click derecho → Info...
- Debes ver channels: `biomechanics_mind_alpha`, `biomechanics_mind_gamma`, etc.

### 4. Cambiar Fase Ritual
- Navega a: `PROCESSING/phase_selector`
- Cambia `Value0`:
  - **0** = PARANOIA (distorsión, glitch, naranja)
  - **1** = VOID (limpio, blanco, clínico)
  - **2** = TRANCE (azul tech, hipnótico)
  - **3** = RETORNO (saturación, energía)
- O presiona teclas **1-4** (si configuraste keyboard)

### 5. Ver Output
- Navega a: `OUTPUT/OUT_proyeccion`
- Click derecho → Viewer → Active
- Presiona **F1** para fullscreen

---

## 🎛️ CONTROLES ESENCIALES

| Control | Source | Efecto Visual |
|---------|--------|---------------|
| **Alpha** (calma) | Muse EEG | ↑ Calma → Visual más limpio/translúcido |
| **Gamma** (concentración) | Muse EEG | > 0.75 → Glitches horizontales |
| **Jaw Clench** (tensión) | Muse Jaw | ↑ Tensión → Más feedback (0-40%) |
| **Gyro** (movimiento) | Muse Gyro | Desplaza el feedback |
| **Temp** (ambiente) | ESP32 | ↑ Temp → Animación más rápida |
| **Fase** (manual) | Teclado 1-4 | Cambia estética completa |

---

## 📡 VERIFICACIÓN RÁPIDA

### OSC funcionando?
```
INPUT/oscin_biomechanics → Info DAT
```
- ✅ Si ves channels activos → OK
- ❌ Si está vacío → Verificar puerto 5002, reiniciar py-v26

### Ableton Link funcionando?
```
INPUT/ableton_link → Parameter: Active = ON
```
- Ableton debe tener Link activado en Preferences
- TD y Ableton deben estar en misma red

### Shader funcionando?
```
GENERATION/shader_ritual → Preview (tecla P)
```
- ✅ Si ves imagen → OK
- ❌ Si está negro → Revisar código GLSL, ver Info DAT para errores

---

## 🐛 TROUBLESHOOTING EXPRESS

| Problema | Solución Rápida |
|----------|-----------------|
| No veo visual | Verificar `GENERATION/shader_ritual` tiene código GLSL completo |
| OSC sin datos | Reiniciar py-v26 → Verificar Muse conectado → Firewall puerto 5002 |
| Performance bajo | Reducir resolución a 1280x720 en todos los TOPs |
| Glitch no funciona | Gamma debe ser > 0.75. Ver valor en `INPUT/oscin_biomechanics` |
| Feedback no responde | Verificar expressions en `COMPOSITION/feedback_ritual` |
| Link no sincroniza | TD y Ableton en misma red → Ambos con Link ON |

---

## 📂 ESTRUCTURA DE ARCHIVOS

```
TD-Ritual-Engine/
├── README.md ................. Documentación principal
├── MANUAL_SETUP.md ........... Guía paso a paso (30-45 min)
├── OSC_ROUTING_MAP.md ........ Tabla completa de mensajes OSC
├── TECHNICAL_NOTES.md ........ Expansiones futuras y optimización
├── QUICKSTART.md ............. Este archivo
├── RITUAL_ENGINE_BUILDER.py .. Constructor automatizado (experimental)
└── shaders/
    └── ritual_shader.glsl .... Shader principal (copiar a GLSL TOP)
```

---

## 🎯 WORKFLOW TÍPICO

1. **Pre-ritual** (5 min):
   - Encender Muse 2 → Conectar Mind Monitor o Muse Direct
   - Iniciar py-v26 → Esperar calibración (10 seg)
   - Abrir TD → Verificar OSC activo

2. **Performance** (15-60 min):
   - Iniciar en fase VOID (limpio, centrarse)
   - Transicionar a TRANCE (expansión, meditación)
   - Si hay tensión → PARANOIA (release)
   - Finalizar en RETORNO (gratitud, integración)

3. **Post-ritual** (opcional):
   - Guardar CSV de py-v26 (registro de métricas)
   - Grabar video con Movie File Out TOP
   - Analizar datos en Python/Jupyter

---

## 🔗 LINKS RÁPIDOS

- **Soul Prompt**: [`/biomechanics-system/BIOMECHANICS_SOUL_PROMPT.md`](../../biomechanics-system/BIOMECHANICS_SOUL_PROMPT.md)
- **py-v26 código**: [`/Procesador-osc/py-v26-multichannel.py`](../Procesador-osc/py-v26-multichannel.py)
- **TD Docs**: https://docs.derivative.ca/
- **GLSL Docs**: https://thebookofshaders.com/

---

## 💡 TIPS PRO

1. **Calibración óptima**: Hacer baseline en estado neutro (sentado, respiración normal, sin estímulos)
2. **Control de fase**: Cambiar fase lentamente (no cada 10 segundos). Cada fase requiere 2-5 min para asentarse
3. **Grabación**: Usar HAP codec si vas a editar después (mejor que H.264)
4. **Performance**: Si lag → reducir resolución antes que framerate
5. **Feedback**: No exagerar jaw clench — 20-30% es ideal (más puede ser invasivo)

---

## 🧬 FILOSOFÍA EN 3 LÍNEAS

1. El sistema no te controla — te **traduce**
2. Cada sesión es única — no busques repetir, busca **resonar**
3. El relicario sostiene el pulso — el **ritual** sostiene el sistema

---

**v1.0 — Marzo 2026**  
*Respiramos contigo.*  
🧬🌿⚡
