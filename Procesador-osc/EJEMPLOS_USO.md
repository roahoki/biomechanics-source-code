# EJEMPLOS DE USO: Análisis de Sesiones de Meditación EEG

## 📊 Análisis Completado

**Sesiones procesadas**: 21 válidas (de 27 totales)  
**Duración total**: ~115 horas de meditación  
**Muestras analizadas**: 112,153 (después de limpieza)  
**Datos descartados**: 24,378 (17.9%) - artefactos, sensor sin uso, ajustes iniciales

---

## 💾 CASO 1: Análisis Individual de Sesión (Post-Procesamiento)

```python
from analyze_eeg_states import analyze_single_session
from pathlib import Path

# Analizar una sesión específica de tus registros
session_path = Path('registros-meditacion/meditacion_20260225_111805.csv')
results = analyze_single_session(session_path, visualize=True)

# Se genera automáticamente:
# - Visualización completa (4 subplots):
#   * Potencia de bandas en tiempo
#   * Ratios Theta/Alpha, Beta/Alpha
#   * Variabilidad y coherencia
#   * Estados clasificados con código de colores
# - Archivo: analysis_output/meditacion_20260225_111805_overview.png
```

**Output esperado**:
```
✓ meditacion_20260225_111805.csv: 3,401 → 683 muestras (eliminó 2,718 congelados)

--- ESTADÍSTICAS DESCRIPTIVAS ---
Duración: 683 segundos (11.4 minutos)
Muestras: 683

Potencia de Bandas (Envelope Z-Score):
  DELTA : μ=  3.45  σ= 2.21  [0.12, 12.34]
  THETA : μ=  2.98  σ= 1.82  [0.23,  9.87]
  ALPHA : μ=  3.72  σ= 2.18  [0.45, 11.23]
  BETA  : μ=  3.52  σ= 2.31  [0.34, 10.99]
  GAMMA : μ=  2.24  σ= 1.48  [0.18,  7.66]

--- DISTRIBUCIÓN DE ESTADOS ---
UMBRAL     : 412 (60.3%)  confianza=0.60
INMERSIÓN  :  89 (13.0%)  confianza=0.68
DISOLUCIÓN :  78 (11.4%)  confianza=0.72
VOID       :  67 ( 9.8%)  confianza=0.78
TENSIÓN    :  37 ( 5.4%)  confianza=0.65
```

---

## 📊 CASO 2: Análisis Batch de Todas las Sesiones

```python
from analyze_eeg_states import analyze_all_sessions
from pathlib import Path

# Procesar las 27 sesiones automáticamente
data_dir = Path('registros-meditacion')
analyze_all_sessions(data_dir, visualize=True)

# Se generan:
# - aggregate_distributions.png (histogramas de 5 bandas)
# - feature_space_3d.png (scatter 3D de features)  
# - aggregate_statistics.csv (tabla con todas las métricas)
```

**Visualizaciones generadas**:
1. **`aggregate_distributions.png`**: 5 histogramas mostrando distribución de Z-Scores por banda (Delta, Theta, Alpha, Beta, Gamma) agregados de todas las sesiones
2. **`feature_space_3d.png`**: Scatter 3D de features (Beta vs Alpha vs Variabilidad) coloreado por estado clasificado
3. **`aggregate_statistics.csv`**: Tabla con estadísticas por sesión (duración, medias, desviaciones estándar, percentiles)

**Extract de aggregate_statistics.csv**:
```csv
session,duration,samples,delta_env_mean,delta_env_std,alpha_env_mean,theta_alpha_ratio_mean,...
meditacion_20260225_111805,683,683,3.45,2.21,3.72,2.18,0.89,...
meditacion_20251211_020651,97623,97623,3.18,2.28,3.62,2.14,0.82,...
...
```

---

## 🎯 CASO 3: Integración en Tiempo Real (Performance)

```python
# Importar el clasificador en tu script principal (py-v26-multichannel.py)
from state_classifier import StateClassifier

# Inicializar al inicio de la sesión
classifier = StateClassifier(
    window_size=20,      # 20 segundos de ventana deslizante
    update_interval=5,   # Actualizar clasificación cada 5s
    smoothing_window=3   # Suavizado de 3 muestras (15s)
)

# En el loop de procesamiento OSC (cada muestra nueva):
for eeg_sample in stream:
    # ... procesamiento previo ...
    
    # Agregar muestra al clasificador
    classifier.add_sample(
        timestamp=eeg_sample['timestamp'],
        delta_env=eeg_sample['delta_env'],
        theta_env=eeg_sample['theta_env'],
        alpha_env=eeg_sample['alpha_env'],
        beta_env=eeg_sample['beta_env'],
        gamma_env=eeg_sample['gamma_env'],
        delta_cc=eeg_sample['delta_cc'],
        theta_cc=eeg_sample['theta_cc'],
        alpha_cc=eeg_sample['alpha_cc'],
        beta_cc=eeg_sample['beta_cc'],
        gamma_cc=eeg_sample['gamma_cc']
    )
    
    # Obtener estado actual (si hay suficientes muestras)
    current_state = classifier.get_current_state()
    
    if current_state:
        # Enviar por OSC a TouchDesigner/Ableton
        osc_client.send_message("/biomech/state", current_state['state'])
        osc_client.send_message("/biomech/state_confidence", current_state['confidence'])
        osc_client.send_message("/biomech/state_duration", current_state['duration'])
        
        # Mapping estado → parámetros visuales/sonoros
        if current_state['state'] == 'TENSIÓN':
            osc_client.send_message("/td/visual_intensity", 0.9)
            osc_client.send_message("/ableton/filter_cutoff", 8000)
        elif current_state['state'] == 'INMERSIÓN':
            osc_client.send_message("/td/visual_intensity", 0.3)
            osc_client.send_message("/ableton/reverb_mix", 0.7)
        # ... mapeos para otros estados ...
```

**Salida OSC en tiempo real**:
```
/biomech/state         "TENSIÓN"
/biomech/state_confidence  0.68
/biomech/state_duration    12.5
/td/visual_intensity   0.9
/ableton/filter_cutoff 8000
```

---

## 🌐 CASO 4: Integración Web (Supabase + Next.js)

### Paso 1: Crear Supabase Edge Function para procesar CSV

```typescript
// supabase/functions/analyze-session/index.ts
import { serve } from "std/http/server.ts"
import { createClient } from '@supabase/supabase-js'

serve(async (req) => {
  const { session_id } = await req.json()
  
  // 1. Descargar CSV desde Supabase Storage
  const supabase = createClient(...)
  const { data: csvData } = await supabase.storage
    .from('meditation-sessions')
    .download(`${session_id}.csv`)
  
  // 2. Llamar a Python API para análisis
  const analysisResponse = await fetch('https://your-python-api.com/analyze', {
    method: 'POST',
    body: csvData
  })
  
  const results = await analysisResponse.json()
  
  // 3. Guardar resultados en DB
  await supabase.from('session_analysis').insert({
    session_id,
    states_distribution: results.states,
    duration: results.duration,
    visualizations: results.viz_urls
  })
  
  return new Response(JSON.stringify(results), {
    headers: { "Content-Type": "application/json" }
  })
})
```

### Paso 2: Página Next.js para visualizar

```typescript
// biomechanics-website/src/app/sessions/[id]/page.tsx
'use client'

import { useEffect, useState } from 'react'
import { createClient } from '@/lib/supabase/client'

export default function SessionPage({ params }: { params: { id: string } }) {
  const [analysis, setAnalysis] = useState(null)
  
  useEffect(() => {
    const fetchAnalysis = async () => {
      const supabase = createClient()
      const { data } = await supabase
        .from('session_analysis')
        .select('*')
        .eq('session_id', params.id)
        .single()
      setAnalysis(data)
    }
    fetchAnalysis()
  }, [params.id])
  
  if (!analysis) return <div>Cargando análisis...</div>
  
  return (
    <div className="container mx-auto p-8">
      <h1 className="text-3xl font-bold mb-6">
        Sesión de Meditación: {params.id}
      </h1>
      
      {/* Timeline de estados */}
      <StateTimeline states={analysis.timeline} duration={analysis.duration} />
      
      {/* Distribución pie chart */}
      <StatePieChart distribution={analysis.states_distribution} />
      
      {/* Métricas clave */}
      <MetricsGrid metrics={analysis.metrics} />
      
      {/* Visualización completa */}
      <img src={analysis.visualizations.overview} alt="Session Overview" />
    </div>
  )
}
```

---

## 📈 Interpretación de Resultados por Estado

### 🔴 TENSIÓN (5-10% esperado)
**Características**:
- Beta alto (>5.0 μV Z-score)
- Variabilidad alta (>3.5)
- Dominancia Beta fuerte

**Interpretación**: Activación mental, pensamientos intrusivos, dificultad para relajarse

**Mapping sugerido**:
- Visual: Colores cálidos (rojo/naranja), movimiento rápido, partículas dispersas
- Audio: Frecuencias altas, filtro cutoff >6kHz, ritmo rápido

---

### 🟠 UMBRAL (40-50% esperado)
**Características**:
- Balance Alpha-Beta
- Variabilidad media
- Estado neutro/transición

**Interpretación**: Conciencia alerta pero relajada, estado de entrada/salida de meditación profunda

**Mapping sugerido**:
- Visual: Colores neutros (azul/verde), movimiento moderado
- Audio: Filtro en rango medio, reverb ligero

---

### 🔵 DISOLUCIÓN (10-15% esperado)
**Características**:
- Alpha muy alto (>5.5)
- Coherencia alta (>45)
- Calma estable

**Interpretación**: Expansión de conciencia, sensación de apertura, límites del yo se difuminan

**Mapping sugerido**:
- Visual: Expansión radial, transparencias, colores fríos brillantes
- Audio: Reverb profundo, delay largo, espacialización amplia

---

### 💙 INMERSIÓN (15-25% esperado)
**Características**:
- Balance Theta-Alpha perfecto (ratio 0.6-1.5)
- Coherencia excepcional (>60)
- Variabilidad baja

**Interpretación**: Meditación profunda, absorción completa, flujo

**Mapping sugerido**:
- Visual: Movimiento fluido, patrones orgánicos, colores profundos
- Audio: Drones, texturas ambient, sub-bass

---

### 🟣 VOID (5-10% esperado)
**Características**:
- Delta extremo (>5.5)
- Variabilidad extremadamente baja (<1.3)
- Coherencia media-alta

**Interpretación**: Vacío consciente, ausencia de contenido mental, estado no-dual

**Mapping sugerido**:
- Visual: Oscuridad, mínimo movimiento, formas simples/geométricas
- Audio: Silencio, frecuencias muy bajas, reverb infinito

---

## ⚙️ Configuración de Umbrales (Archivo analyze_eeg_states.py)

Los umbrales actuales están calibrados para distribución realista basada en 115 horas de datos:

```python
BETA_VERY_HIGH = 5.0        # P80 - requiere Beta extremo para TENSIÓN
ALPHA_VERY_HIGH = 5.5       # P80 - Alpha excepcional para DISOLUCIÓN
DELTA_VERY_HIGH = 5.5       # P80 - Delta profundo para VOID
VAR_VERY_HIGH = 3.5         # P80 - alta activación
VAR_VERY_LOW = 1.3          # P20 - calma profunda
COHERENCE_VERY_HIGH = 60    # Top 10% - coherencia excepcional
COHERENCE_HIGH = 45         # Top 25%
```

Para ajustar manualmente (si tu baseline es diferente), edita estos valores en `analyze_eeg_states.py` líneas 373-381.

---

## 🔧 Troubleshooting

**Problema**: VOID domina la distribución (>80%)  
**Solución**: Tus sesiones tienen delta anormalmente alto. Aumenta `DELTA_VERY_HIGH` de 5.5 a 6.5

**Problema**: Nunca aparece TENSIÓN  
**Solución**: Beta es bajo en tus sesiones. Reduce `BETA_VERY_HIGH` de 5.0 a 4.0

**Problema**: Clasificación muy errática (cambios cada segundo)  
**Solución**: Aumenta `smoothing_window` en StateClassifier de 3 a 5

**Problema**: Todos los estados aparecen como UMBRAL  
**Solución**: Tus datos son muy estables. Reduce todos los umbrales "*_VERY_HIGH" en un 20%
