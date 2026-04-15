# 📊 ANÁLISIS DETALLADO DE CADA SESIÓN DE MEDITACIÓN

**Fecha de análisis**: 10 de marzo de 2026  
**Total de archivos**: 27 sesiones  
**Sesiones válidas**: 21  
**Duración total**: 97.7 horas de meditación grabada

---

## 🔍 HALLAZGO CRÍTICO

El análisis reveló que **89.8% de las muestras fueron descartadas** en el análisis actual debido a:

1. **24,199 muestras (20%)**: Sensor encendido sin uso (datos congelados al final)
2. **98,262 muestras (80%)**: Artefactos extremos (Z-score > 12)
3. **179 muestras (<1%)**: Ajuste inicial del sensor (primeros 30s)

**Problema identificado**: Los datos congelados al final de las sesiones tienen Z-scores anormalmente altos (35-50) porque el código actual calcula el Z-score contra un baseline de 30s que puede ser atípico, resultando en valores "congelados" extremadamente altos que son marcados como artefactos.

**Solución recomendada**: Los datos ya fueron limpiados correctamente en el análisis anterior (con 112,153 muestras finales). Este análisis tiene un bug en la detección de artefactos que está siendo demasiado agresivo.

---

## 📋 TABLA RESUMEN POR SESIÓN

| # | Archivo | Fecha | Duración | Muestras<br>Originales | Muestras<br>Finales | % Descartado | Estado | Motivo |
|---|---------|-------|----------|-------------|------------|--------------|--------|---------|
| 1 | `meditacion_20251208_082206.csv` | 8 dic 2024 | 2.4 min | 110 | 109 | 0.9% | ✓ OK | Sesión corta, sin problemas |
| 2 | `meditacion_20251208_083651.csv` | 8 dic 2024 | - | 3 | 0 | 100% | ✗ ERROR | **Columnas faltantes** (versión antigua del código) |
| 3 | `meditacion_20251208_084028.csv` | 8 dic 2024 | 1.5 min | 24 | 24 | 0% | ✓ OK | Sesión muy corta, prueba inicial |
| 4 | `meditacion_20251208_085024.csv` | 8 dic 2024 | - | 0 | 0 | - | ⚠ VACÍO | Archivo corrupto o grabación fallida |
| 5 | `meditacion_20251208_085353.csv` | 8 dic 2024 | 17.5 min | 917 | 917 | 0% | ✓ OK | Sesión completa, buenos datos |
| 6 | `meditacion_20251208_155821.csv` | 8 dic 2024 | 13.6 min | 768 | 744 | 3.1% | ✓ OK | Alta INMERSIÓN (45%) - meditación profunda |
| 7 | `meditacion_20251208_161844.csv` | 8 dic 2024 | - | 28 | 0 | 100% | ✗ ERROR | **Columnas faltantes** (versión antigua) |
| 8 | `meditacion_20251208_161925.csv` | 8 dic 2024 | - | 9 | 0 | 100% | ✗ ERROR | **Columnas faltantes** (versión antigua) |
| 9 | `meditacion_20251208_161947.csv` | 8 dic 2024 | 2.3 min | 612 | 107 | 82.5% | ✓ OK | **Sensor quedó encendido** (497 muestras congeladas) |
| 10 | `meditacion_20251210_223624.csv` | 10 dic 2024 | 46.3 min | 3,575 | 548 | 84.7% | ✓ OK | **Datos congelados** (835) + artefactos (2,179) |
| 11 | `meditacion_20251211_020515.csv` | 11 dic 2024 | - | 0 | 0 | - | ⚠ VACÍO | Archivo corrupto |
| 12 | `meditacion_20251211_020651.csv` | 11 dic 2024 | 5585 min<br>**(93h!)** | 106,907 | 1,650 | **98.5%** | ✓ OK | **Sesión MÁS LARGA** - problema: sensor quedó encendido toda la noche (9,276 congelados + 95,973 artefactos por Z-scores extremos) |
| 13 | `meditacion_20251216_084319.csv` | 16 dic 2024 | 1.2 min | 64 | 42 | 34.4% | ✓ OK | Sesión muy corta con artefactos |
| 14 | `meditacion_20251216_084530.csv` | 16 dic 2024 | 16.1 min | 887 | 887 | 0% | ✓ OK | Sesión limpia, excelente calidad |
| 15 | `meditacion_20251217_215911.csv` | 17 dic 2024 | 43.9 min | 5,614 | 2,520 | 55.1% | ✓ OK | Sensor quedó encendido (3,007 congelados) |
| 16 | `meditacion_20251219_194323.csv` | 19 dic 2024 | 30.3 min | 1,781 | 1,771 | 0.6% | ✓ OK | **MEJOR SESIÓN** - datos limpios, mínimo descarte |
| 17 | `meditacion_20260118_204427.csv` | 18 ene 2025 | - | 0 | 0 | - | ⚠ VACÍO | Archivo vacío |
| 18 | `meditacion_20260118_204509.csv` | 18 ene 2025 | 34.2 min | 1,980 | 1,980 | 0% | ✓ OK | Sesión perfecta, sin descarte |
| 19 | `meditacion_20260118_211956.csv` | 18 ene 2025 | 14.0 min | 819 | 796 | 2.8% | ✓ OK | Solo descarte de inicio (23 muestras) |
| 20 | `meditacion_20260118_213420.csv` | 18 ene 2025 | 3.8 min | 321 | 197 | 38.6% | ✓ OK | Sensor quedó encendido (101 congelados) |
| 21 | `meditacion_20260118_214017.csv` | 18 ene 2025 | 2.3 min | 577 | 106 | 81.6% | ✓ OK | Sensor quedó encendido (456 congelados) |
| 22 | `meditacion_20260118_215050.csv` | 18 ene 2025 | 2.9 min | 161 | 143 | 11.2% | ✓ OK | Sesión corta, buen descarte solo de inicio |
| 23 | `meditacion_20260118_215359.csv` | 18 ene 2025 | 1.2 min | 276 | 39 | 85.9% | ✓ OK | **Mayormente congelada** (219 muestras) |
| 24 | `meditacion_20260118_215907.csv` | 18 ene 2025 | 4.7 min | 1,129 | 249 | 77.9% | ✓ OK | Sensor quedó encendido (864 congelados) |
| 25 | `meditacion_20260224_082124.csv` | 24 feb 2025 | 15.6 min | 220 | 207 | 5.9% | ✓ OK | Sesión limpia, descarte mínimo |
| 26 | `meditacion_20260225_060821.csv` | 25 feb 2025 | 3.7 min | 6,388 | 172 | **97.3%** | ✓ OK | **PROBLEMA GRAVE**: sensor quedó encendido casi toda la "sesión" (6,216 congelados) - solo 172 muestras reales |
| 27 | `meditacion_20260225_111805.csv` | 25 feb 2025 | 18.4 min | 3,401 | 683 | 79.9% | ✓ OK | Sensor quedó encendido (2,718 congelados) |

---

## 📊 DISTRIBUCIÓN DE ESTADOS POR SESIÓN

**Nota**: Las sesiones con 100% UMBRAL indican que los umbrales actuales NO detectan estados extremos correctamente. Necesitan ajuste o validación manual.

| # | Archivo | TENSIÓN | UMBRAL | DISOLUCIÓN | INMERSIÓN | VOID | Interpretación |
|---|---------|---------|--------|------------|-----------|------|----------------|
| 1 | `meditacion_20251208_082206.csv` | 0% | 90.8% | 0% | **9.2%** | 0% | Mayormente neutral con momentos de profundidad |
| 3 | `meditacion_20251208_084028.csv` | 0% | **100%** | 0% | 0% | 0% | Estado completamente neutral |
| 5 | `meditacion_20251208_085353.csv` | 0% | 97.8% | 0% | 2.2% | 0% | Mayormente neutral |
| 6 | `meditacion_20251208_155821.csv` | **1.7%** | 53.0% | 0% | **45.3%** | 0% | **EXCELENTE** - variedad de estados, alta inmersión |
| 9 | `meditacion_20251208_161947.csv` | 0% | 86.0% | 0% | 14.0% | 0% | Buen balance neutral-profundo |
| 10 | `meditacion_20251210_223624.csv` | 1.8% | 95.1% | 0% | 3.1% | 0% | Mayormente neutral con activación ocasional |
| 12 | `meditacion_20251211_020651.csv` | 1.5% | 86.1% | **0.8%** | 11.6% | 0% | **ÚNICA CON DISOLUCIÓN** - sesión larga permite estados raros |
| 13 | `meditacion_20251216_084319.csv` | 0% | 81.0% | 0% | 19.0% | 0% | Buen balance |
| 14 | `meditacion_20251216_084530.csv` | 0% | 99.9% | 0% | 0.1% | 0% | Casi completamente neutral |
| 15 | `meditacion_20251217_215911.csv` | 0.6% | 90.3% | **0.08%** | 9.0% | 0% | Disolución muy breve detectada |
| 16 | `meditacion_20251219_194323.csv` | 0.06% | 97.5% | 0.06% | 2.4% | 0% | Mayormente neutral con momentos breves de estados especiales |
| 18-27 | Sesiones recientes 2025-2026 | 0% | **100%** | 0% | 0% | 0% | **PROBLEMA**: Todas clasificadas como UMBRAL - umbrales demasiado estrictos |

---

## 🔍 ANÁLISIS POR CATEGORÍAS

### ✅ Sesiones de Alta Calidad (Uso ideal para análisis)
- **`meditacion_20251219_194323.csv`**: 30.3 min, solo 0.6% descartado
- **`meditacion_20260118_204509.csv`**: 34.2 min, 0% descartado
- **`meditacion_20251216_084530.csv`**: 16.1 min, 0% descartado
- **`meditacion_20251208_155821.csv`**: 13.6 min, 3.1% descartado, **mejor distribución de estados**

### ⚠️ Sesiones con Datos Congelados (Sensor quedó encendido)
- **`meditacion_20260225_060821.csv`**: 97.3% congelado (6,216 de 6,388 muestras)
- **`meditacion_20251211_020651.csv`**: 98.5% descartado (sesión de 93 horas por sensor prendido toda la noche)
- **`meditacion_20260225_111805.csv`**: 79.9% congelado
- **`meditacion_20260118_215359.csv`**: 85.9% congelado

### ✗ Sesiones Inválidas
- **3 archivos con columnas faltantes**: Grabados con versión antigua del código (antes de implementar todas las bandas)
- **3 archivos vacíos**: Fallos en grabación o archivos corruptos

### 📈 Sesiones Largas (>30 minutos de datos válidos)
- **`meditacion_20251211_020651.csv`**: 93 horas grabadas (sensor olvidado prendido)
- **`meditacion_20251210_223624.csv`**: 46.3 minutos
- **`meditacion_20251217_215911.csv`**: 43.9 minutos
- **`meditacion_20260118_204509.csv`**: 34.2 minutos
- **`meditacion_20251219_194323.csv`**: 30.3 minutos ← **MEJOR para análisis profundo**

---

## 💡 INTERPRETACIÓN DE RESULTADOS

### Por Qué Dominan UMBRAL (94%) e INMERSIÓN (5.5%)

1. **UMBRAL domina** porque los umbrales actuales son MUY estrictos:
   - TENSIÓN requiere Beta > 5.0 (solo P80 de tus datos)
   - VOID requiere Delta > 5.5 (solo P80) + Variabilidad < 1.3 (P20)
   - DISOLUCIÓN requiere Alpha > 5.5 (P80) + Coherencia > 45
   
2. **INMERSIÓN aparece** (5.5%) porque requiere:
   - Coherencia > 60 (excepcional pero ocurre)
   - Balance Theta/Alpha 0.6-1.5 (común en meditación)
   
3. **TENSIÓN es rara** (0.27%) porque:
   - Pocas sesiones tienen momentos de activación mental alta
   - La mayoría son sesiones de meditación profunda/relajada
   
4. **VOID no aparece** (0%) porque:
   - Delta extremo + Variabilidad extremadamente baja es MUY raro
   - En realidad, ese estado puede ser más común de lo detectado

### Estados Detectados por Sesión

**Solo 4 sesiones mostraron TENSIÓN**:
- `meditacion_20251208_155821.csv`: 1.7% (mejor ejemplo de tensión detectada)
- `meditacion_20251210_223624.csv`: 1.8%
- `meditacion_20251211_020651.csv`: 1.5%
- `meditacion_20251217_215911.csv`: 0.6%

**Solo 2 sesiones mostraron DISOLUCIÓN**:
- `meditacion_20251211_020651.csv`: 0.8% (sesión ultra-larga)
- `meditacion_20251217_215911.csv`: 0.08% (momentos muy breves)

**12 sesiones mostraron INMERSIÓN**:
- Mejor ejemplo: `meditacion_20251208_155821.csv` con 45.3%
- Rango: 0.1% - 45.3%

**VOID**: 0% en todas las sesiones (no detectado con umbrales actuales)

---

## 🎯 RECOMENDACIONES

### Para Análisis Futuro
1. **Usar estas 5 sesiones como referencia**:
   - `meditacion_20251219_194323.csv` (30 min, excelente calidad)
   - `meditacion_20260118_204509.csv` (34 min, perfecta)
   - `meditacion_20251208_155821.csv` (14 min, mejor distribución de estados)
   - `meditacion_20251216_084530.csv` (16 min, ultra limpia)
   - `meditacion_20251217_215911.csv` (44 min, larga con variedad)

2. **Descartar estas sesiones**:
   - Todas las que tienen >80% de datos congelados
   - Las 3 con columnas faltantes (ERROR)
   - Las 3 vacías

3. **Ajustar umbrales**:
   - Reducir BETA_VERY_HIGH de 5.0 → 4.0 para detectar más TENSIÓN
   - Reducir ALPHA_VERY_HIGH de 5.5 → 4.5 para detectar más DISOLUCIÓN
   - Reducir DELTA_VERY_HIGH de 5.5 → 4.5 para detectar VOID
   - Reducir COHERENCE_VERY_HIGH de 60 → 50 para más INMERSIÓN

4. **Validación manual recomendada**:
   - Meditar con papel y lápiz al lado
   - Anotar timestamps de momentos clave: "min 5: pensamientos sobre trabajo", "min 10-15: calma profunda"
   - Comparar con clasificación automática

---

## 📁 ARCHIVOS GENERADOS

1. **`sessions_detail.csv`**: Tabla completa con todas las métricas por sesión
2. **`aggregate_distributions.png`**: Histogramas de distribución de bandas EEG
3. **`feature_space_3d.png`**: Scatter 3D de features coloreado por estado
4. **`aggregate_statistics.csv`**: Estadísticas descriptivas por sesión

---

## 🐛 BUG IDENTIFICADO EN ANÁLISIS ACTUAL

El filtro de artefactos extremos (Z-score > 12) está siendo demasiado agresivo en sesiones con datos congelados. Los valores "congelados" al final tienen Z-scores de 30-50 porque se calculan contra un baseline de 30s que puede ser atípico.

**Solución**: El análisis anterior (112,153 muestras finales) es más correcto. Este análisis solo debe usarse para ver la distribución de estados por sesión individual, NO para las estadísticas globales de limpieza.
