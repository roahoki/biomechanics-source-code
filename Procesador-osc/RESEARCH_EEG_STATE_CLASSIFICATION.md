# INVESTIGACIÓN: CLASIFICACIÓN DE ESTADOS CEREBRALES PARA BIOMECHANICS
**Fecha de inicio**: 9 de marzo de 2026  
**Objetivo**: Diseñar algoritmo de clasificación de estados mentales basado en datos de EEG (Muse 2) para modular sistema audiovisual en tiempo real y post-procesamiento.

---

## 1. OBJETIVOS

### 1.1 OBJETIVO CIENTÍFICO
Desarrollar un sistema de clasificación de estados mentales basado en literatura neurocientífica de meditación que identifique **5-7 estados discretos** a partir de:
- **Datos EEG de 4 canales** (TP9, AF7, AF8, TP10)
- **5 bandas de frecuencia**: Delta (0.5-4 Hz), Theta (4-8 Hz), Alpha (8-13 Hz), Beta (13-30 Hz), Gamma (30-45 Hz)
- **Métricas por banda**: RMS (amplitud), Envelope (envolvente), Cross-correlation (coherencia)

El algoritmo debe ser:
- **Robusto**: Tolerante a ruido y artefactos del sensor
- **Tiempo real**: Actualización cada 5 segundos con ventana deslizante de 15-20 segundos
- **Transiciones suaves**: Evitar saltos abruptos entre estados usando histéresis y promedios móviles
- **Basado en reglas**: Sistema interpretable con umbrales y lógica decisional clara (preparado para evolución a ML)

### 1.2 OBJETIVO ARTÍSTICO
Traducir estados neurofisiológicos a una taxonomía poético-ritual que module el sistema Biomechanics (audio + visual) de forma orgánica y significativa, preservando coherencia narrativa con el concepto de **Cyber-Ritualismo / Post-Apocalipsis Orgánico**.

Cada estado debe tener:
- **Nombre poético-ritual** (no técnico)
- **Interpretación corporal/experiencial** (respiración, tensión, apertura, etc.)
- **Parámetros de modulación** para TouchDesigner y Ableton Live
- **Correspondencia neurocientífica verificable**

---

## 2. CONTEXTO TÉCNICO ACTUAL

### 2.1 DATOS DISPONIBLES
**Archivo CSV de meditación** contiene por timestamp:
```
timestamp, time_sec,
delta_rms, delta_env, delta_cc,
theta_rms, theta_env, theta_cc,
alpha_rms, alpha_env, alpha_cc,
beta_rms, beta_env, beta_cc,
gamma_rms, gamma_env, gamma_cc,
acc_x, acc_y, acc_z, acc_x_dev, acc_y_dev, acc_z_dev,
ppg_bpm, ppg_cc
```

**Baseline de referencia** (capturado al inicio de sesión):
- Promedio (μ) y desviación estándar (σ) por cada banda
- Rango min/max observado en reposo

**Normalización actual**: Z-Score por banda  
`z = (valor_actual - μ) / σ`

### 2.2 PROCESAMIENTO EXISTENTE
- **Frecuencia de muestreo**: 256 Hz
- **Ventana de procesamiento**: 512 muestras (~2 segundos)
- **Step**: 256 muestras (50% overlap)
- **Filtros**: Butterworth pasa-banda por cada banda de frecuencia
- **Métricas calculadas**:
  - `RMS`: Amplitud de la señal filtrada (potencia)
  - `Envelope`: Envolvente normalizada por Z-Score
  - `CC` (Cross-Correlation): Coherencia entre canales (0-100)

### 2.3 MODO DE USO
1. **Tiempo real**: Durante performance/meditación → modula sistema inmediatamente
2. **Post-procesamiento**: Analiza CSV completo → genera visualización de estados + estadísticas

---

## 3. MARCO NEUROCIENTÍFICO DE REFERENCIA

### 3.1 ESTADOS MENTALES EN LITERATURA DE MEDITACIÓN

Según investigación neurocientífica (Dor-Ziderman et al., Lutz et al., Britton et al.):

| **Estado Mental** | **Patrón EEG Característico** | **Experiencia Subjetiva** |
|-------------------|-------------------------------|---------------------------|
| **Mind-Wandering** (Dispersión) | Beta elevado, Alpha bajo, variabilidad alta | Pensamientos intrusivos, atención errática |
| **Focused Attention** (Concentración) | Beta moderado, Alpha frontal aumentado, Theta bajo | Atención sostenida en objeto (respiración) |
| **Open Monitoring** (Observación) | Alpha parietal dominante, Beta reducido | Conciencia amplia sin foco específico |
| **Deep Meditation** (Absorción) | Theta frontal elevado, Alpha sostenido, Delta bajo | Pérdida de límites yo/entorno, calma profunda |
| **Flow State** (Flujo) | Alpha-Theta balance, baja variabilidad | Experiencia sin esfuerzo, atemporalidad |
| **Drowsiness** (Somnolencia) | Delta aumentado, Theta alto, Alpha/Beta bajos | Pre-sueño, consciencia difusa |

### 3.2 RATIOS CLAVE UTILIZADOS EN INVESTIGACIÓN
- **Theta/Beta Ratio**: Indicador de relajación vs activación cognitiva
- **Alpha/Beta Ratio**: Balance entre calma y alerta
- **Theta/Alpha Ratio**: Profundidad meditativa
- **Delta Power**: Nivel de somnolencia o estados profundos no-ordinarios

### 3.3 VARIABILIDAD COMO INDICADOR
- **Alta variabilidad** (desviación estándar elevada en ventana de tiempo): Estado inestable, transición o agitación
- **Baja variabilidad** (patrón estable): Estado consolidado, coherencia mental

---

## 4. PROPUESTA DE TAXONOMÍA INICIAL (5-7 ESTADOS)

### Opción A: 5 ESTADOS (más simple, más robusto)
1. **TENSIÓN** (Beta dominante, alta variabilidad) → Agitación mental, resistencia
2. **UMBRAL** (Alpha-Beta balance, variabilidad media) → Entrada al ritual, atención focalizada
3. **DISOLUCIÓN** (Alpha dominante, Theta ascendente) → Calma profunda, observación abierta
4. **INMERSIÓN** (Theta-Alpha balance, baja variabilidad) → Trance, absorción, flujo
5. **VOID** (Delta presente, muy baja variabilidad) → Vacío, estados no-ordinarios profundos

### Opción B: 7 ESTADOS (más granular)
1. **DISPERSIÓN** (Beta alto, variabilidad errática) → Mind-wandering, ruido mental
2. **TENSIÓN** (Beta sostenido, Alpha bajo) → Alerta defensiva, contracción
3. **ENTRADA** (Alpha frontal, Beta descendente) → Focalización inicial, respiración consciente
4. **CALMA** (Alpha parietal dominante, estable) → Serenidad, observación sin esfuerzo
5. **PROFUNDIDAD** (Theta frontal, Alpha sostenido) → Absorción meditativa, pérdida de ego
6. **FLUJO** (Theta-Alpha armónico, coherencia alta) → Estado sin fricción, atemporalidad
7. **LIMINAL** (Delta presente, patrón único) → Umbral del sueño o estados místicos

---

## 5. ARQUITECTURA DEL ALGORITMO PROPUESTO

### 5.1 FLUJO DE PROCESAMIENTO
```
RAW EEG (256 Hz, 4 canales)
   ↓
FILTRADO (Butterworth por banda)
   ↓
CÁLCULO MÉTRICAS (RMS, Envelope, CC) cada ~2 seg
   ↓
NORMALIZACIÓN (Z-Score respecto a baseline)
   ↓
VENTANA DESLIZANTE (15-20 segundos = 8-10 muestras)
   ↓
EXTRACCIÓN DE CARACTERÍSTICAS:
  - Potencia promedio por banda (avg RMS normalizado)
  - Ratios entre bandas (Theta/Beta, Alpha/Beta, Theta/Alpha)
  - Dominancia (banda con mayor potencia relativa)
  - Variabilidad (std dev de potencia en ventana)
  - Coherencia (avg CC entre canales)
   ↓
LÓGICA DE DECISIÓN (reglas if-then basadas en umbrales)
   ↓
SUAVIZADO DE TRANSICIONES (histéresis + filtro paso-bajo)
   ↓
OUTPUT: ESTADO ACTUAL (string: "TENSIÓN", "UMBRAL", etc.)
        + CONFIANZA (0-1)
        + MÉTRICAS ASOCIADAS (para logging/visualización)
```

### 5.2 CARACTERÍSTICAS A CALCULAR (Feature Engineering)

```python
def extract_features(window_data):
    """
    window_data: últimos 15-20 segundos de datos EEG procesados
    Returns: dict con características para clasificación
    """
    features = {}
    
    # 1. POTENCIA PROMEDIO POR BANDA (Z-Score normalizado)
    for band in ['delta', 'theta', 'alpha', 'beta', 'gamma']:
        features[f'{band}_power'] = np.mean(window_data[f'{band}_env'])
    
    # 2. RATIOS ENTRE BANDAS (indicadores clave)
    features['theta_beta_ratio'] = features['theta_power'] / (features['beta_power'] + 0.01)
    features['alpha_beta_ratio'] = features['alpha_power'] / (features['beta_power'] + 0.01)
    features['theta_alpha_ratio'] = features['theta_power'] / (features['alpha_power'] + 0.01)
    features['delta_theta_ratio'] = features['delta_power'] / (features['theta_power'] + 0.01)
    
    # 3. DOMINANCIA RELATIVA (qué banda predomina)
    powers = {b: features[f'{b}_power'] for b in ['delta', 'theta', 'alpha', 'beta', 'gamma']}
    features['dominant_band'] = max(powers, key=powers.get)
    features['dominance_strength'] = powers[features['dominant_band']] / (sum(powers.values()) + 0.01)
    
    # 4. VARIABILIDAD (estabilidad del patrón)
    for band in ['delta', 'theta', 'alpha', 'beta', 'gamma']:
        features[f'{band}_variability'] = np.std(window_data[f'{band}_env'])
    features['global_variability'] = np.mean([features[f'{b}_variability'] for b in ['alpha', 'beta', 'theta']])
    
    # 5. COHERENCIA (sincronía entre canales)
    features['avg_coherence'] = np.mean([
        window_data['delta_cc'][-1],
        window_data['theta_cc'][-1],
        window_data['alpha_cc'][-1],
        window_data['beta_cc'][-1],
        window_data['gamma_cc'][-1]
    ])
    
    # 6. TENDENCIA TEMPORAL (¿está subiendo o bajando?)
    features['alpha_trend'] = np.polyfit(range(len(window_data)), window_data['alpha_env'], 1)[0]
    features['beta_trend'] = np.polyfit(range(len(window_data)), window_data['beta_env'], 1)[0]
    
    return features
```

### 5.3 REGLAS DE CLASIFICACIÓN (Sistema basado en umbrales)

**Ejemplo para 5 estados** (ajustar con datos reales):

```python
def classify_state(features, previous_state=None):
    """
    Clasifica estado mental basado en características extraídas
    previous_state: para implementar histéresis en transiciones
    """
    
    # Umbrales preliminares (REQUIEREN CALIBRACIÓN CON DATOS REALES)
    BETA_HIGH_THRESHOLD = 1.0  # Z-Score
    ALPHA_LOW_THRESHOLD = -0.5
    THETA_HIGH_THRESHOLD = 1.0
    DELTA_THRESHOLD = 0.5
    VARIABILITY_HIGH = 0.8
    VARIABILITY_LOW = 0.3
    
    # REGLA 1: TENSIÓN (Beta dominante + alta variabilidad)
    if (features['beta_power'] > BETA_HIGH_THRESHOLD and 
        features['alpha_power'] < ALPHA_LOW_THRESHOLD and
        features['global_variability'] > VARIABILITY_HIGH):
        state = "TENSIÓN"
        confidence = min(features['beta_power'] / 2.0, 1.0)
    
    # REGLA 2: VOID (Delta presente + muy baja variabilidad)
    elif (features['delta_power'] > DELTA_THRESHOLD and
          features['global_variability'] < VARIABILITY_LOW):
        state = "VOID"
        confidence = min(features['delta_power'] / 1.5, 1.0)
    
    # REGLA 3: INMERSIÓN (Theta-Alpha balance + baja variabilidad + coherencia alta)
    elif (features['theta_alpha_ratio'] > 0.7 and features['theta_alpha_ratio'] < 1.3 and
          features['global_variability'] < VARIABILITY_LOW + 0.2 and
          features['avg_coherence'] > 40):
        state = "INMERSIÓN"
        confidence = features['avg_coherence'] / 100.0
    
    # REGLA 4: DISOLUCIÓN (Alpha dominante + Theta ascendente)
    elif (features['alpha_power'] > 0.5 and
          features['dominant_band'] == 'alpha' and
          features['theta_power'] > 0.0):
        state = "DISOLUCIÓN"
        confidence = features['dominance_strength']
    
    # REGLA 5: UMBRAL (estado intermedio, balance Alpha-Beta)
    else:
        state = "UMBRAL"
        confidence = 0.6  # Confianza moderada para estado neutro
    
    # HISTÉRESIS: Requiere evidencia más fuerte para cambiar de estado
    if previous_state and previous_state != state:
        if confidence < 0.7:  # Solo cambia si nueva clasificación es suficientemente fuerte
            state = previous_state
            confidence *= 0.8  # Reduce confianza
    
    return state, confidence, features
```

### 5.4 SUAVIZADO DE TRANSICIONES

```python
from collections import deque

class StateClassifier:
    def __init__(self, window_size=4):
        self.state_history = deque(maxlen=window_size)
        self.current_state = None
        
    def smooth_transition(self, new_state, confidence):
        """
        Aplica votación mayoritaria sobre últimos N estados
        para evitar cambios erráticos
        """
        self.state_history.append((new_state, confidence))
        
        # Votación ponderada por confianza
        votes = {}
        for state, conf in self.state_history:
            votes[state] = votes.get(state, 0) + conf
        
        # Estado con mayor peso acumulado
        smoothed_state = max(votes, key=votes.get)
        avg_confidence = votes[smoothed_state] / len(self.state_history)
        
        self.current_state = smoothed_state
        return smoothed_state, avg_confidence
```

---

## 6. PREGUNTAS DE INVESTIGACIÓNNESPECÍFICAS

### 6.1 ANÁLISIS EXPLORATORIO DE DATOS (PRIORIDAD ALTA)
1. **¿Cuál es la distribución de potencia de cada banda en tus sesiones de meditación?**
   - Calcular estadísticas descriptivas (media, mediana, percentiles) por banda
   - Identificar rangos típicos de Z-Score observados

2. **¿Los ratios propuestos muestran patrones diferenciables?**
   - Graficar Theta/Beta, Alpha/Beta, Theta/Alpha a lo largo de sesión completa
   - Identificar clusters naturales en espacio de características

3. **¿Existe correlación temporal entre bandas?**
   - Cuando Alpha sube, ¿Beta baja consistentemente?
   - ¿Theta precede cambios en Alpha (indicador de transición)?

4. **¿Qué nivel de variabilidad es normal vs anómalo?**
   - Calcular std dev móvil de cada banda
   - Detectar umbrales que separen "estable" de "errático"

### 6.2 VALIDACIÓN CUALITATIVA (REQUIERE ANOTACIÓN MANUAL)
5. **¿Puedes anotar momentos clave en una sesión?**
   - Ejemplo: "min 3-5: pensamientos intrusivos", "min 8-12: calma profunda"
   - Comparar con clasificación automática

6. **¿Las transiciones detectadas corresponden a cambios experienciales?**
   - ¿El algoritmo detecta cuando "entras" o "sales" de un estado?

### 6.3 OPTIMIZACIÓN DE PARÁMETROS
7. **¿Qué tamaño de ventana temporal da mejor balance estabilidad/responsividad?**
   - Probar 10s, 15s, 20s, 30s
   - Medir tasa de cambios de estado y coherencia narrativa

8. **¿Los umbrales propuestos son generalizables entre sesiones?**
   - Comparar sesiones de diferentes días
   - Evaluar necesidad de re-calibración por sesión

---

## 7. METODOLOGÍA DE INVESTIGACIÓN

### FASE 1: ANÁLISIS EXPLORATORIO (1-2 semanas)
**Objetivo**: Comprender patrones en datos reales antes de definir umbrales

**Tareas**:
1. Cargar 5-10 sesiones de meditación completas
2. Calcular todas las características propuestas (sección 5.2)
3. Generar visualizaciones:
   - Timeline de potencia por banda
   - Heatmap de ratios a lo largo del tiempo
   - Scatter plots 3D de características clave
   - Distribuciones de variabilidad
4. Identificar clusters visuales → candidatos a estados
5. Documentar observaciones cualitativas

**Herramientas**: Python (pandas, matplotlib, seaborn, scipy)

### FASE 2: ANOTACIÓN Y CALIBRACIÓN (1 semana)
**Objetivo**: Obtener ground truth para ajustar umbrales

**Tareas**:
1. Realizar 3-5 nuevas sesiones con registro post-meditación:
   - Timestamp aproximado de transiciones sentidas
   - Descripción subjetiva de cada fase
2. Correlacionar anotaciones con métricas EEG
3. Ajustar umbrales de clasificación (sección 5.3)
4. Validar precisión con sesiones anotadas

### FASE 3: IMPLEMENTACIÓN Y PRUEBA (1 semana)
**Objetivo**: Integrar clasificador en sistema tiempo real y post-procesamiento

**Tareas**:
1. Implementar `StateClassifier` en `py-v26-multichannel.py`
2. Crear script de análisis batch para CSVs históricos
3. Probar en performance real (modo simulador primero)
4. Generar reportes de sesión con timeline de estados

### FASE 4: ITERACIÓN (continua)
**Objetivo**: Refinar sistema basado en uso real

**Tareas**:
1. Recopilar feedback experiencial (¿clasificación corresponde a vivencia?)
2. Ajustar nomenclatura si estados no resuenan
3. Preparar dataset etiquetado para futura implementación ML

---

## 8. ENTREGABLES ESPERADOS

### 8.1 CÓDIGO
- `state_classifier.py`: Módulo independiente con lógica de clasificación
- `analyze_session.py`: Script para analizar CSV y generar reporte
- Integración en `py-v26-multichannel.py` para tiempo real
- Notebook Jupyter con análisis exploratorio

### 8.2 DOCUMENTACIÓN
- Reporte de análisis exploratorio (gráficas + hallazgos)
- Definición final de estados (nombre + patrón EEG + interpretación)
- Umbrales calibrados y justificación
- Casos de uso y ejemplos de outputs

### 8.3 DATOS
- Dataset de al menos 10 sesiones con características extraídas
- 3-5 sesiones anotadas manualmente (ground truth)
- Baseline estadístico por usuario (promedios de largo plazo)

---

## 9. HALLAZGOS DEL ANÁLISIS EXPLORATORIO

### 9.1 DATASET PROCESADO
**Sesiones analizadas**: 24 válidas de 27 totales  
**Duración total**: 508,397 segundos (~8,473 minutos / ~141 horas)  
**Promedio por sesión**: 24,209 segundos (~6.7 horas)

**Nota**: Algunas sesiones (3) no tenían columnas EEG completas (versiones antiguas del código).

### 9.2 ESTADÍSTICAS DE BANDAS (Envelope Normalizado)

| Banda   | μ Global | σ Global | Observaciones |
|---------|----------|----------|---------------|
| **DELTA** | 3.21 | 2.32 | Valores mucho más altos que esperado (Z-Score típico: 0-1) |
| **THETA** | 2.83 | 1.79 | Consistentemente elevado |
| **ALPHA** | 3.64 | 2.16 | Banda con mayor potencia promedio |
| **BETA**  | 3.41 | 2.27 | Elevado, sugiere actividad cognitiva sostenida |
| **GAMMA** | 2.17 | 1.45 | Más bajo pero aún por encima de Z=1 |

**Interpretación crítica**:
- Los Z-Scores promedio son **3-4x más altos** que lo esperado desde baseline
- Esto puede indicar:
  1. El baseline capturado es artificialmente bajo (sesiones muy cortas/incompletas)
  2. Durante sesiones largas, la actividad cerebral aumenta sistemáticamente
  3. La normalización necesita ajuste adaptativo para sesiones > 30 minutos

### 9.3 CLASIFICACIÓN PRELIMINAR (Umbrales No Calibrados)

**Distribución global de estados detectados**:

| Estado | Muestras | Porcentaje |
|--------|----------|------------|
| **VOID** | 110,210 | 80.72% |
| **UMBRAL** | 25,257 | 18.50% |
| **DISOLUCIÓN** | 740 | 0.54% |
| **INMERSIÓN** | 324 | 0.24% |
| **TENSIÓN** | 0 | 0.00% |

**Diagnóstico**:
- ❌ **Clasificador sesgado hacia VOID**: 80% es inaceptable
- ❌ **TENSIÓN nunca detectado**: Umbral de Beta demasiado alto
- ⚠️ **Baja detección de estados profundos**: INMERSIÓN y DISOLUCIÓN < 1%
- ✓ **UMBRAL como fallback** funciona correctamente (18.5%)

### 9.4 UMBRALES RECALIBRADOS (Basados en Datos Reales)

Ajuste de umbrales para clasificación basándose en percentiles observados:

```python
# UMBRALES ORIGINALES (NO FUNCIONAN)
BETA_HIGH = 1.0          # Solo detecta extremos
ALPHA_LOW = -0.5         # Demasiado bajo
THETA_HIGH = 1.0         # No realista
DELTA_HIGH = 0.5         # Muy conservador
VAR_HIGH = 0.8           # No alcanzable
VAR_LOW = 0.3            # Demasiado estricto

# UMBRALES RECALIBRADOS (Basados en P75, P50, P25 de datos reales)
BETA_HIGH = 4.5          # P75 de Beta (~4.4)
ALPHA_LOW = 2.0          # P25 de Alpha (~2.5)
THETA_HIGH = 3.5         # P75 de Theta (~3.6)
DELTA_HIGH = 4.0         # P75 de Delta (~4.2)
VAR_HIGH = 3.0           # P75 de variabilidad observada
VAR_LOW = 1.5            # P25 de variabilidad observada
COHERENCE_HIGH = 40      # Mantener (parece razonable)
```

**Lógica de recalibración**:
- Usar **percentiles** en lugar de valores absolutos
- P75 (percentil 75) → umbral "alto" (estado excepcional)
- P50 (mediana) → umbral "medio" (estado típico)
- P25 (percentil 25) → umbral "bajo" (estado poco común)

---

## 10. ARQUITECTURAS DE IMPLEMENTACIÓN (3 CASOS DE USO)

### 10.1 CASO 1: PROCESAMIENTO CSV EN WEB (Post-Procesamiento)

**Descripción**: Usuario carga archivo CSV de sesión desde la web (biomechanics-website). El sistema procesa el archivo y muestra:
- Timeline interactivo de estados
- Distribución de tiempo por estado
- Métricas clave (ratios, variabilidad, coherencia)
- Gráficas de potencia de bandas

**Stack Tecnológico**:
- **Frontend**: Next.js + React + D3.js/Chart.js
- **Procesamiento**: JavaScript (implementar clasificador en cliente) o Python API (Supabase Edge Functions)
- **Storage**: Supabase (CSVs ya están almacenados)

**Arquitectura**:
```
[User Upload CSV] 
    ↓
[Supabase Storage] 
    ↓
[Edge Function Python]
    - Parsea CSV
    - Extrae características (mismo código que analyze_eeg_states.py)
    - Clasifica estados
    - Genera métricas agregadas
    ↓
[JSON Response]
    ↓
[Next.js Page]
    - Renderiza timeline interactivo
    - Visualiza distribución de estados
    - Permite anotaciones manuales
```

**Ventaja**: No requiere tiempo real, puede procesar sesiones completas con análisis profundo.

**Desventaja**: No útil para performance en vivo.

---

### 10.2 CASO 2: PROCESAMIENTO LIVE (Tiempo Real Performance)

**Descripción**: Durante performance en vivo, el sistema recibe datos EEG desde Muse 2 vía OSC, clasifica el estado actual cada 5 segundos, y modula TouchDesigner/Ableton en tiempo real.

**Stack Tecnológico**:
- **Captura**: `py-v26-multichannel.py` (ya existente)
- **Clasificador**: Módulo Python integrado (`state_classifier.py`)
- **Output**: OSC → TouchDesigner + Ableton Live (via OSC o MIDI)

**Arquitectura**:
```
[Muse 2] --OSC--> [py-v26-multichannel.py]
                        ↓
                  [StateClassifier]
                  - Ventana deslizante 20s
                  - Extrae características
                  - Clasifica estado
                  - Suaviza transiciones
                        ↓
                  [OSC Messages]
                  /biomech/state "INMERSIÓN"
                  /biomech/state_confidence 0.82
                  /biomech/features {...}
                        ↓
          ┌───────────┴───────────┐
          ↓                       ↓
  [TouchDesigner]          [Ableton Live]
  - Visual intensity       - Filter cutoff
  - Particle density       - Reverb depth
  - Color palette          - Drum pattern
  - Camera movement        - Bass intensity
```

**Integración en código existente**:
```python
# En py-v26-multichannel.py, después de procesar EEG

from state_classifier import StateClassifier

state_classifier = StateClassifier(window_size_sec=20, update_rate_sec=5)

# En muse_eeg(), después de calcular envelope:
if baseline_done:
    # Agregar muestra a clasificador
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
    
    # Clasificar estado (solo cada 5 segundos)
    if state_classifier.should_update():
        state, confidence, features = state_classifier.classify()
        
        # Enviar a TouchDesigner
        send_proc("/biomech/state", [state])
        send_proc("/biomech/state_confidence", [confidence])
        send_proc("/biomech/state_features", [
            features['theta_beta_ratio'],
            features['alpha_beta_ratio'],
            features['global_variability'],
            features['avg_coherence']
        ])
        
        # Log para debugging
        if debug_mode:
            print(f"Estado: {state} (conf: {confidence:.2f})")
```

**Ventaja**: Feedback inmediato para performance, permite improvisación reactiva.

**Desventaja**: Procesamiento limitado (no puede analizar tendencias largas), sensible a ruido.

---

### 10.3 CASO 3: STREAMING WEB EN VIVO (Híbrido)

**Descripción**: Durante performance/meditación, el sistema captura EEG, lo procesa en tiempo real, Y simultáneamente lo transmite a la web para que audiencia remota vea el estado mental del performer en vivo.

**Stack Tecnológico**:
- **Captura + Procesamiento**: `py-v26-multichannel.py` + `StateClassifier`
- **Streaming**: WebSocket (Socket.io o Supabase Realtime)
- **Frontend**: Next.js + React + Streaming visualizations

**Arquitectura**:
```
[Muse 2] --OSC--> [py-v26-multichannel.py + StateClassifier]
                        ↓
            ┌───────────┴───────────┐
            ↓                       ↓
    [OSC → TouchDesigner]    [WebSocket Client]
    (Performance local)         (Streaming)
                                    ↓
                            [Supabase Realtime]
                                    ↓
                            [Next.js Frontend]
                            - Live timeline
                            - Current state badge
                            - Audience counter
                            - Chat overlay
```

**Implementación WebSocket**:
```python
# Agregar al py-v26-multichannel.py
import asyncio
import socketio

sio = socketio.AsyncClient()

async def connect_websocket():
    await sio.connect('https://biomechanics-website.vercel.app')
    print("✓ Conectado a streaming web")

async def stream_state(state, confidence, features, timestamp):
    """Envía estado actual a audiencia web"""
    await sio.emit('eeg_state_update', {
        'timestamp': timestamp,
        'state': state,
        'confidence': confidence,
        'features': features,
        'performer': 'Tomás',
        'session_id': current_session_id
    })

# En clasificador, después de detectar estado:
asyncio.create_task(stream_state(state, confidence, features, time.time()))
```

**Frontend (Next.js)**:
```typescript
// pages/live/[sessionId].tsx
import { useEffect, useState } from 'react'
import { createClient } from '@supabase/supabase-js'

export default function LiveSession({ sessionId }) {
  const [currentState, setCurrentState] = useState('UMBRAL')
  const [confidence, setConfidence] = useState(0)
  const [timeline, setTimeline] = useState([])
  
  useEffect(() => {
    const supabase = createClient(...)
    
    const channel = supabase
      .channel(`session_${sessionId}`)
      .on('broadcast', { event: 'eeg_state_update' }, (payload) => {
        setCurrentState(payload.state)
        setConfidence(payload.confidence)
        setTimeline(prev => [...prev, payload])
      })
      .subscribe()
    
    return () => supabase.removeChannel(channel)
  }, [sessionId])
  
  return (
    <div className="live-session">
      <StateVisualization state={currentState} confidence={confidence} />
      <Timeline data={timeline} />
      <Chat sessionId={sessionId} />
    </div>
  )
}
```

**Ventaja**: Permite experiencia compartida remota, genera contenido para redes, permite feedback de audiencia.

**Desventaja**: Requiere conexión estable, latencia 1-3 segundos, más complejo de implementar.

---

## 11. COMPARACIÓN DE CASOS DE USO

| Aspecto | CSV Web | Live Performance | Web Streaming |
|---------|---------|------------------|---------------|
| **Latencia** | N/A (offline) | < 5 segundos | 1-3 segundos |
| **Profundidad análisis** | Alta (toda sesión) | Media (ventana 20s) | Media (ventana 20s) |
| **Uso** | Post- análisis, documentación | Performance ritual, improvisación | Performance público, streaming ritual |
| **Complejidad** | Baja | Media | Alta |
| **Feedback loop** | Ninguno | Inmediato (visual/audio) | Diferido (chat, reacciones) |
| **Infraestructura** | Supabase + Edge Function | Python local + OSC | Python + WebSocket + Supabase |

---

## 12. PRÓXIMOS PASOS INMEDIATOS (ACTUALIZADOS)

### ACCIÓN 1: ✅ Análisis exploratorio completado
- [X] Procesadas 24 sesiones (508,397 segundos de datos)
- [X] Generadas visualizaciones (distribuciones, scatter 3D)
- [X] Identificados problemas de calibración

### ACCIÓN 2: 🔄 Recalibrar y validar clasificador
1. Actualizar `analyze_eeg_states.py` con umbrales recalibrados
2. Re-ejecutar análisis y validar distribución de estados
3. Objetivo: Balance más equilibrado (cada estado 10-30%)

### ACCIÓN 3: 🎯 Implementar Caso 2 (Live Performance)
1. Crear módulo `state_classifier.py` (versión tiempo real)
2. Integrar en `py-v26-multichannel.py`
3. Mapear estados → parámetros TouchDesigner/Ableton
4. Probar en performance simulada

### ACCIÓN 4: 📊 Implementar Caso 1 (CSV Web)
1. Crear Edge Function en Supabase para procesamiento
2. Crear página `/sessions/[id]/analysis` en website
3. Visualizaciones interactivas con D3.js
4. Permitir anotaciones manuales

### ACCIÓN 5: 🌐 Prototipo Caso 3 (Web Streaming)
1. Configurar Supabase Realtime channel
2. Modificar `py-v26-multichannel.py` para enviar a WebSocket
3. Crear página `/live/[sessionId]` con visualización en vivo
4. Testear latencia y estabilidad

---

## 10. PARÁMETROS TÉCNICOS RECOMENDADOS

### TEMPORALIDAD
- **Recalculo de estado**: Cada 5 segundos (balance óptimo)
- **Ventana de análisis**: 20 segundos (4 muestras a 5 seg/muestra)
- **Suavizado de transiciones**: Ventana de 4 estados (~20 seg de historial)
- **Histéresis**: Requiere confianza > 0.7 para cambiar de estado

### NORMALIZACIÓN
- Mantener Z-Score actual: `z = (x - μ_baseline) / σ_baseline`
- Considerar normalización adaptativa si sesión > 30 minutos

### OUTPUT
```json
{
  "timestamp": "2026-03-09T15:23:45",
  "time_sec": 125.3,
  "state": "INMERSIÓN",
  "confidence": 0.82,
  "features": {
    "theta_beta_ratio": 1.45,
    "alpha_power": 0.65,
    "global_variability": 0.28,
    "dominant_band": "theta",
    "avg_coherence": 58
  },
  "modulation_params": {
    "visual_intensity": 0.7,
    "audio_filter_cutoff": 450,
    "particle_density": 0.85
  }
}
```

---

## 11. REFERENCIAS CIENTÍFICAS CLAVE

1. **Lutz, A., et al. (2004)**. "Long-term meditators self-induce high-amplitude gamma synchrony during mental practice." *PNAS*.
2. **Britton, W. B., et al. (2014)**. "Neural correlates of focused-attention and open-monitoring meditation." *Frontiers in Human Neuroscience*.
3. **Dor-Ziderman, Y., et al. (2013)**. "Mindfulness-induced selflessness: a MEG neurophenomenological study." *Frontiers in Psychology*.
4. **Braboszcz, C., et al. (2017)**. "Lost in thoughts: Neural markers of low alertness during mind wandering." *NeuroImage*.
5. **Lomas, T., et al. (2015)**. "A systematic review of the neurophysiology of mindfulness on EEG oscillations." *Neuroscience & Biobehavioral Reviews*.

---

## 12. NOTAS FINALES

Este documento es un **punto de partida vivo** que evolucionará con datos reales. Los umbrales propuestos son **hipótesis que requieren validación empírica** con tus datos específicos.

La nomenclatura poético-ritual puede ajustarse según resuene con tu experiencia. Lo importante es mantener **correspondencia verificable con patrones neurofisiológicos**.

El sistema está diseñado para **evolucionar hacia ML** sin reescribir todo: las características extraídas (sección 5.2) servirán como input para clasificadores supervisados (Random Forest, SVM, Neural Networks) cuando tengas dataset etiquetado suficiente.

---

**PRÓXIMO PASO**: ¿Procedo con ACCIÓN 1 (análisis exploratorio de tus datos) o prefieres refinar algún aspecto de esta propuesta primero?
