# RESUMEN DE INVESTIGACIÓN: CLASIFICACIÓN DE ESTADOS EEG
**Fecha**: 9 de marzo de 2026  
**Dataset**: 24 sesiones, 508,397 segundos (~141 horas)  
**Estado**: Prototipo funcional completado ✅

---

## 🎯 LOGROS PRINCIPALES

### 1. ANÁLISIS EXPLORATORIO COMPLETADO
- ✅ Procesadas 24 sesiones válidas de meditación
- ✅ Generadas distribuciones de potencia por banda
- ✅ Visualizaciones: timelines, scatter 3D, distribuciones agregadas
- ✅ Identificados patrones y rangos típicos

### 2. ARQUITECTURA DE 3 CASOS DE USO DEFINIDA
1. **CSV Web** (Post-procesamiento): Análisis profundo de sesiones cargadas
2. **Live Performance** (Tiempo real): Modulación de TouchDesigner/Ableton
3. **Web Streaming** (Híbrido): Transmisión en vivo a audiencia remota

### 3. MÓDULOS DE CÓDIGO IMPLEMENTADOS
- ✅ `analyze_eeg_states.py`: Script completo de análisis exploratorio
- ✅ `state_classifier.py`: Módulo reutilizable para clasificación en tiempo real
- ✅ Integración lista para `py-v26-multichannel.py`

### 4. SISTEMA DE 5 ESTADOS DEFINIDO (Opción A)
1. **TENSIÓN** - Beta dominante, alta variabilidad
2. **UMBRAL** - Balance Alpha-Beta, estado intermedio
3. **DISOLUCIÓN** - Alpha dominante, Theta presente
4. **INMERSIÓN** - Balance Theta-Alpha, coherencia alta
5. **VOID** - Delta elevado, muy baja variabilidad

---

## 📊 ESTADÍSTICAS CLAVE DEL DATASET

### Potencia Promedio por Banda (Envelope Z-Score)
| Banda | μ Global | σ Global | Percentil 25 | Mediana | Percentil 75 |
|-------|----------|----------|--------------|---------|--------------|
| Delta | 3.21 | 2.32 | ~2.0 | ~3.2 | ~4.2 |
| Theta | 2.83 | 1.79 | ~1.8 | ~2.8 | ~3.6 |
| Alpha | 3.64 | 2.16 | ~2.5 | ~3.6 | ~4.6 |
| Beta  | 3.41 | 2.27 | ~2.2 | ~3.4 | ~4.4 |
| Gamma | 2.17 | 1.45 | ~1.3 | ~2.2 | ~3.0 |

**Observación crítica**: Los Z-Scores son 3-4x más altos que el rango esperado (0-1). Esto sugiere que el baseline capturado es sistemáticamente más bajo que la actividad durante las sesiones largas.

---

## 🔬 CALIBRACIÓN DE UMBRALES

### Iteración 1: Umbrales Preliminares (Literatura Neurocientífica)
```python
BETA_HIGH = 1.0
ALPHA_LOW = -0.5
THETA_HIGH = 1.0
DELTA_HIGH = 0.5
VAR_HIGH = 0.8
VAR_LOW = 0.3
```
**Resultado**: 80.72% VOID, 18.50% UMBRAL, 0.78% otros estados  
**Diagnóstico**: Umbrales demasiado conservadores para datos reales

### Iteración 2: Umbrales Recalibrados (Basados en Percentiles)
```python
BETA_HIGH = 4.5      # P75 de Beta
ALPHA_LOW = 2.0      # P25 de Alpha
THETA_HIGH = 3.5     # P75 de Theta
DELTA_HIGH = 4.0     # P75 de Delta
VAR_HIGH = 3.0       # P75 de variabilidad observada
VAR_LOW = 1.5        # P25 de variabilidad observada
COHERENCE_HIGH = 40  # Basado en datos típicos
```
**Resultado (prioridad original)**: 73.59% VOID, 18.42% UMBRAl, 7.49% INMERSIÓN, 0.51% DISOLUCIÓN  
**Mejora**: Mejor detección de INMERSIÓN, pero aún sesgado a VOID

### Iteración 3: Ajuste de Prioridades (Reordenamiento de Reglas)
**Cambio**: Evaluar INMERSIÓN y DISOLUCIÓN ANTES que VOID  
**Resultado**: 80.73% INMERSIÓN, 18.80% UMBRAL, 0.41% VOID, 0.06% DISOLUCIÓN  
**Diagnóstico**: Ahora sesgado hacia INMERSIÓN (coherencia ~50 supera threshold de 40)

---

## ⚖️ BALANCE ÓPTIMO (PENDIENTE DE AFINACIÓN)

### Propuesta de Umbrales Balanceados (Iteración 4)
```python
# Ajustar coherencia para INMERSIÓN (más restrictivo)
COHERENCE_HIGH = 55  # Aumentar de 40 a 55

# Ajustar variabilidad para DISOLUCIÓN (más permisivo)
DISOLUCIÓN_VAR_MAX = 3.5  # Permitir mayor variabilidad

# Ajustar Delta para VOID (más restrictivo)
DELTA_HIGH = 4.5  # Aumentar de 4.0 a 4.5

# Mantener otros umbrales
BETA_HIGH = 4.5
ALPHA_LOW = 2.0
VAR_HIGH = 3.0
VAR_LOW = 1.5
```

**Distribución objetivo esperada**:
- TENSIÓN: 5-10% (estados de agitación/resistencia)
- UMBRAL: 20-30% (estado intermedio/transición)
- DISOLUCIÓN: 15-25% (calma profunda con Alpha)
- INMERSIÓN: 20-30% (estados meditativos profundos)
- VOID: 10-15% (estados muy profundos/no-ordinarios)

---

## 🚀 PRÓXIMOS PASOS INMEDIATOS

### 1. VALIDACIÓN CUALITATIVA (Alta Prioridad)
Necesitas meditar con el sensor y **anotar manualmente** qué sientes en cada momento:
- Timestamp: inicio de cada fase sentida
- Descripción subjetiva: "pensamientos intrusivos", "calma sin esfuerzo", "muy profundo"
- Eventos físicos: movimiento, somnolencia, distracciones

**Objetivo**: Crear ground truth para validar clasificador

**Método sugerido**:
```
1. Meditar 15-20 minutos con Muse 2 capturando datos
2. Inmediatamente después, revisar el CSV con timeline
3. Marcar timestamps donde recuerdas transiciones
4. Comparar con estados clasificados automáticamente
5. Ajustar umbrales basado en discrepancias
```

### 2. IMPLEMENTACIÓN EN VIVO (Caso 2)
Integrar `state_classifier.py` en `py-v26-multichannel.py`:

```python
# Agregar al inicio del archivo
from state_classifier import StateClassifier

# Después de baseline
state_classifier = StateClassifier(
    window_size_sec=20,
    update_rate_sec=5
)

# En muse_eeg(), después de calcular envelope:
if baseline_done:
    state_classifier.add_sample({
        'time_sec': elapsed_time,
        'delta_env': bands['delta']['env'],
        'theta_env': bands['theta']['env'],
        'alpha_env': bands['alpha']['env'],
        'beta_env': bands['beta']['env'],
        'gamma_env': bands['gamma']['env'],
        'delta_cc': bands['delta']['cc'],
        'theta_cc': bands['theta']['cc'],
        'alpha_cc': bands['alpha']['cc'],
        'beta_cc': bands['beta']['cc'],
        'gamma_cc': bands['gamma']['cc'],
    })
    
    if state_classifier.should_update():
        state, confidence, features = state_classifier.classify()
        
        # Enviar a TouchDesigner
        send_proc("/biomech/state", [state])
        send_proc("/biomech/state_confidence", [confidence])
        
        # Mapeo estado → parámetros visuales/audio
        state_params = {
            'TENSIÓN': {'visual_intensity': 1.0, 'filter_cutoff': 8000, 'color': 'red'},
            'UMBRAL': {'visual_intensity': 0.6, 'filter_cutoff': 2000, 'color': 'orange'},
            'DISOLUCIÓN': {'visual_intensity': 0.4, 'filter_cutoff': 800, 'color': 'blue'},
            'INMERSIÓN': {'visual_intensity': 0.2, 'filter_cutoff': 400, 'color': 'purple'},
            'VOID': {'visual_intensity': 0.1, 'filter_cutoff': 200, 'color': 'black'},
        }
        
        params = state_params[state]
        send_proc("/biomech/visual_intensity", [params['visual_intensity']])
        send_proc("/biomech/filter_cutoff", [params['filter_cutoff']])
```

### 3. IMPLEMENTACIÓN CSV WEB (Caso 1)
Crear Edge Function en Supabase:

```typescript
// supabase/functions/analyze-session/index.ts
import { serve } from "https://deno.land/std@0.168.0/http/server.ts"
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2'

serve(async (req) => {
  const { session_id } = await req.json()
  
  // 1. Cargar CSV desde Storage
  const supabase = createClient(...)
  const { data: csv } = await supabase.storage
    .from('meditation-sessions')
    .download(`${session_id}.csv`)
  
  // 2. Procesar con Python (PyCon o Deno Python binding)
  const analysis = await processEEGData(csv)
  
  // 3. Retornar JSON con estados clasificados
  return new Response(JSON.stringify(analysis), {
    headers: { 'Content-Type': 'application/json' }
  })
})
```

### 4. PROTOTIPO WEB STREAMING (Caso 3)
Configurar WebSocket en `py-v26-multichannel.py`:

```python
import socketio

sio = socketio.Client()
sio.connect('https://biomechanics-website.vercel.app')

# Al clasificar estado
def on_state_update(state, confidence, features):
    sio.emit('eeg_state', {
        'timestamp': time.time(),
        'state': state,
        'confidence': confidence,
        'features': features.to_dict()
    })
```

---

## 📝 ANOTACIONES PARA SIGUIENTE SESIÓN

### Preguntas Abiertas:
1. ¿Los umbrales deben ser **personalizados por usuario** o **generales**?
2. ¿Necesitas **recalibración automática** durante sesiones largas (>30 min)?
3. ¿Qué peso tiene la **experiencia subjetiva** vs **métricas objetivas**?

### Experimentos Sugeridos:
1. **Test A/B de umbrales**: Comparar 3 configuraciones diferentes en misma sesión
2. **Validación cruzada**: Entrenar con 80% sesiones, validar con 20%
3. **Machine Learning**: Una vez tengas 5-10 sesiones anotadas, entrenar RandomForest

### Datos a Recopilar:
- [ ] 3-5 sesiones con **anotaciones manuales** post-meditación
- [ ] Registro de **eventos externos** (ruidos, movimientos, interrupciones)
- [ ] **Feedback subjetivo** sobre si clasificación corresponde a experiencia

---

## 📦 ARCHIVOS GENERADOS

### Código:
- `analyze_eeg_states.py` - Script de análisis exploratorio (~600 líneas)
- `state_classifier.py` - Módulo clasificador tiempo real (~500 líneas)

### Documentación:
- `RESEARCH_EEG_STATE_CLASSIFICATION.md` - Documento de investigación completo
- `SUMMARY_INVESTIGATION.md` - Este resumen

### Datos:
- `analysis_output/aggregate_statistics.csv` - Estadísticas de 24 sesiones
- `analysis_output/aggregate_distributions.png` - Distribuciones por banda
- `analysis_output/feature_space_3d.png` - Scatter 3D de características
- (27 visualizaciones individuales por sesión, generadas bajo demanda)

---

## ✅ CONCLUSIÓN

Has completado exitosamente la **Fase 1 de la investigación**:
- [X] Análisis exploratorio de dataset real (24 sesiones)
- [X] Definición de arquitectura multi-caso de uso
- [X] Implementación de clasificador modular
- [X] Calibración preliminar de umbrales

**Estado actual**: Sistema funcional con clasificador sensible que requiere afinación basada en validación cualitativa.

**Siguiente hito crítico**: **Sesiones de meditación con anotación manual** para crear ground truth y validar que los estados clasificados corresponden a experiencias subjetivas reales.

---

**Autor**: Tomás (Biomechanics)  
**Asistente de Investigación**: GitHub Copilot (Claude Sonnet 4.5)  
**Última actualización**: 9 de marzo de 2026
