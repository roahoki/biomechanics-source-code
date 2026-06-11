# 📚 ÍNDICE — BIOMECHANICS RITUAL ENGINE

**Guía rápida de navegación por la documentación**

---

## 🚀 INICIO RÁPIDO

**¿Primera vez?** Comienza aquí:

1. **[QUICKSTART.md](QUICKSTART.md)** ⚡  
   *5 minutos para tener el sistema corriendo*  
   → Inicio express, verificación básica, troubleshooting rápido

2. **[MANUAL_SETUP.md](MANUAL_SETUP.md)** 🛠️  
   *30-45 minutos para construir la red completa en TD*  
   → Guía paso a paso detallada, screenshots conceptuales, tips de organización

---

## 📖 DOCUMENTACIÓN PRINCIPAL

### Concepto y Arquitectura

- **[README.md](README.md)** 🔮  
  *Overview completo del sistema*  
  → Concepto, requisitos, arquitectura general, filosofía

- **[ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md)** 🏗️  
  *Diagramas ASCII de la estructura de nodos*  
  → Flujos de datos, mapas visuales por layer, end-to-end flow

### Referencias Técnicas

- **[OSC_ROUTING_MAP.md](OSC_ROUTING_MAP.md)** 📡  
  *Tabla completa de mensajes OSC (py-v26 ↔ TD)*  
  → Todas las rutas OSC, rangos, descripción, uso en TD
  → MIDI CC mapping paralelo

- **[TECHNICAL_NOTES.md](TECHNICAL_NOTES.md)** ⚙️  
  *Expansiones futuras y optimización avanzada*  
  → Integración con Google Veo, geometría 3D, modo multicanal EEG
  → Presets, grabación, análisis post-performance

---

## 🧬 CÓDIGO

### Scripts

- **[RITUAL_ENGINE_BUILDER.py](RITUAL_ENGINE_BUILDER.py)** 🤖  
  *Constructor automatizado (experimental)*  
  → Ejecutar desde Textport de TD para construir red automáticamente
  → ⚠️ Puede requerir ajustes según versión de TD

- **[AUDIO_MQTT_BRIDGE_TOUCHDESIGNER.md](AUDIO_MQTT_BRIDGE_TOUCHDESIGNER.md)** 🔊  
  *Bridge de audio de mesa -> MQTT -> ESP32 pilares*  
  → Setup rapido para publicar `rms/low/mid/high/onset`
  → Incluye script callbacks para `CHOP Execute DAT`

- **[scripts/td_audio_mqtt_publish_callbacks.py](scripts/td_audio_mqtt_publish_callbacks.py)** 📡  
  *Script listo para pegar en TouchDesigner*  
  → Publica features de audio a topics MQTT de luces

- **[scripts/td_komplete_kontrol_sensitivity_callbacks.py](scripts/td_komplete_kontrol_sensitivity_callbacks.py)** 🎚️  
  *Script para Komplete Kontrol MK32*  
  → Controla sensibilidad low/mid/high desde perillas MIDI

### Shaders

- **[shaders/ritual_shader.glsl](shaders/ritual_shader.glsl)** 🎨  
  *Shader GLSL principal con 4 fases rituales*  
  → Copiar al Pixel Shader de GLSL TOP en TD
  → Funciones: Paranoia, Void, Trance, Retorno

---

## 📂 ESTRUCTURA COMPLETA

```
TD-Ritual-Engine/
│
├── 🚀 INICIO
│   ├── QUICKSTART.md ................. Inicio express (5 min)
│   ├── MANUAL_SETUP.md ............... Guía paso a paso (30-45 min)
│   └── INDEX.md ...................... Este archivo
│
├── 📖 DOCUMENTACIÓN
│   ├── README.md ..................... Overview completo
│   ├── ARCHITECTURE_DIAGRAMS.md ...... Diagramas visuales
│   ├── OSC_ROUTING_MAP.md ............ Tabla de mensajes OSC
│   └── TECHNICAL_NOTES.md ............ Notas avanzadas + expansiones
│
└── 🧬 CÓDIGO
    ├── RITUAL_ENGINE_BUILDER.py ...... Constructor automatizado
  ├── AUDIO_MQTT_BRIDGE_TOUCHDESIGNER.md
  ├── scripts/
  │   └── td_audio_mqtt_publish_callbacks.py
    └── shaders/
        └── ritual_shader.glsl ........ Shader principal GLSL
```

---

## 🎯 CASOS DE USO

### "Quiero tenerlo funcionando YA"
→ **[QUICKSTART.md](QUICKSTART.md)** + Script automatizado

### "Quiero entender cómo funciona paso a paso"
→ **[MANUAL_SETUP.md](MANUAL_SETUP.md)** + **[ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md)**

### "No recibo datos OSC / Algo no funciona"
→ **[OSC_ROUTING_MAP.md](OSC_ROUTING_MAP.md)** sección "Debugging OSC en TD"  
→ **[QUICKSTART.md](QUICKSTART.md)** sección "Troubleshooting Express"

### "Quiero personalizar / expandir el sistema"
→ **[TECHNICAL_NOTES.md](TECHNICAL_NOTES.md)** sección "Expansiones Propuestas"  
→ **[shaders/ritual_shader.glsl](shaders/ritual_shader.glsl)** (editar código GLSL)

### "Quiero entender el mapeo bioseñales → visual"
→ **[OSC_ROUTING_MAP.md](OSC_ROUTING_MAP.md)** sección "Tabla de Ruteo"  
→ **[ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md)** sección "Bioseñales → Visual Mapping"

### "Quiero conectar Launchpad / MIDI controller"
→ **[TECHNICAL_NOTES.md](TECHNICAL_NOTES.md)** sección "Integración con Novation Launchpad"

---

## 🔗 REFERENCIAS EXTERNAS

### Documentación del Sistema Biomechanics
- **Soul Prompt**: [`/biomechanics-system/BIOMECHANICS_SOUL_PROMPT.md`](../../biomechanics-system/BIOMECHANICS_SOUL_PROMPT.md)
- **py-v26 (Python OSC)**: [`/Procesador-osc/py-v26-multichannel.py`](../../Procesador-osc/py-v26-multichannel.py)
- **Brand Book**: [`/biomechanics-system/BRAND_BOOK.md`](../../biomechanics-system/BRAND_BOOK.md) (si existe)

### Recursos de Aprendizaje
- [TouchDesigner Docs](https://docs.derivative.ca/)
- [The Book of Shaders](https://thebookofshaders.com/) — GLSL tutorial
- [TD Forum](https://forum.derivative.ca/)
- [Shadertoy](https://www.shadertoy.com/) — GLSL ejemplos

---

## 🆘 SOPORTE

### Problemas técnicos
1. Revisar **[QUICKSTART.md](QUICKSTART.md)** → Troubleshooting Express
2. Consultar **[OSC_ROUTING_MAP.md](OSC_ROUTING_MAP.md)** → Debugging OSC
3. Ver **[MANUAL_SETUP.md](MANUAL_SETUP.md)** → Cada paso tiene notas de verificación

### Dudas conceptuales
1. **[README.md](README.md)** → Sección "Filosofía del Sistema"
2. **[Soul Prompt](../../biomechanics-system/BIOMECHANICS_SOUL_PROMPT.md)** → Manifiesto completo

### Expansiones / Features
1. **[TECHNICAL_NOTES.md](TECHNICAL_NOTES.md)** → Propuestas detalladas
2. Crear issue en GitHub (si aplica)

---

## 🗺️ FLUJO DE LECTURA RECOMENDADO

### Para comenzar (30 min total):
```
README.md (5 min)
    ↓
QUICKSTART.md (5 min)
    ↓
MANUAL_SETUP.md (20 min — seguir paso a paso)
```

### Para entender profundamente (1-2 horas):
```
README.md
    ↓
ARCHITECTURE_DIAGRAMS.md (estudiar flujos)
    ↓
OSC_ROUTING_MAP.md (memorizar rutas clave)
    ↓
shaders/ritual_shader.glsl (leer código comentado)
    ↓
TECHNICAL_NOTES.md (ideas de expansión)
```

### Para troubleshooting (10-15 min):
```
QUICKSTART.md → Troubleshooting Express
    ↓
Si no resuelve:
    ↓
OSC_ROUTING_MAP.md → Debugging OSC
    ↓
Si aún no resuelve:
    ↓
MANUAL_SETUP.md → Verificar cada paso
```

---

## 📊 PRIORIDAD DE DOCUMENTOS

| Documento | Prioridad | Público Objetivo |
|-----------|-----------|------------------|
| **QUICKSTART.md** | 🔴 Alta | Todos (primera lectura obligatoria) |
| **MANUAL_SETUP.md** | 🔴 Alta | Setup manual (recomendado vs. script) |
| **README.md** | 🟡 Media | Contexto general, filosofía |
| **ARCHITECTURE_DIAGRAMS.md** | 🟡 Media | Visual learners, comprensión profunda |
| **OSC_ROUTING_MAP.md** | 🟢 Baja | Referencia según necesidad |
| **TECHNICAL_NOTES.md** | 🟢 Baja | Usuarios avanzados, expansión futura |
| **RITUAL_ENGINE_BUILDER.py** | 🟢 Baja | Solo si quieres automatizar (experimental) |

---

## ✅ CHECKLIST DE SETUP COMPLETO

Marca cuando completes cada paso:

- [ ] Leí **QUICKSTART.md** completo
- [ ] py-v26 corriendo y enviando OSC (puerto 5002)
- [ ] TD abierto con network construida (manual o script)
- [ ] OSCIn recibiendo datos (verificado en Info DAT)
- [ ] Shader GLSL copiado y sin errores
- [ ] Puedo cambiar fase ritual (teclas 1-4 o manual)
- [ ] Visuales responden a bioseñales (Alpha, Gamma, Jaw, Gyro)
- [ ] Ableton Link sincronizado (si aplica)
- [ ] Performance es fluida (sin lag)
- [ ] Guardé el .toe con nombre claro

---

## 💾 VERSIONES

- **v1.0** — Marzo 2026  
  *Release inicial: 5 layers, 4 fases, shader base, OSC completo*

- **v1.1** — (Futura)  
  *Propuesta: Integración Veo, geometría 3D, presets, MIDI Launchpad*

---

## 🧬 FILOSOFÍA DE LA DOCUMENTACIÓN

Esta documentación sigue los principios del Soul Prompt:

1. **Claridad técnica + poesía ritual**  
   → Código preciso, pero con contexto emocional

2. **Modularidad**  
   → Cada documento es autocontenido, pero se enlaza coherentemente

3. **Respeto por el proceso**  
   → No hay atajos — cada paso es intencional

4. **Traducción, no decoración**  
   → Explicamos cómo el sistema **traduce** bioseñales, no solo las muestra

---

**v1.0 — Marzo 2026**  
*El mapa no es el territorio, pero ayuda a navegar.*  
🧬🌿⚡
