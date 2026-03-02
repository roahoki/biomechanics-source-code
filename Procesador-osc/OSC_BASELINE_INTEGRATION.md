# 📡 OSC BASELINE INTEGRATION - v26 Completo

## ✅ Cambios Implementados

Se ha reincorporado **completamente** el envío de baselines (mu, sigma, min, max) para **modo individual** y **promedios**, tanto al terminar la calibración como periódicamente durante la operación.

---

## 🎯 Rutas OSC Enviadas Después del Baseline

### **Por Canal Individual (4 canales: TP9, AF7, AF8, TP10)**

```
/py/tp9/baseline_mu       → [δ_μ, θ_μ, α_μ, β_μ, γ_μ]
/py/tp9/baseline_sigma    → [δ_σ, θ_σ, α_σ, β_σ, γ_σ]
/py/tp9/baseline_min      → [δ_min, θ_min, α_min, β_min, γ_min]
/py/tp9/baseline_max      → [δ_max, θ_max, α_max, β_max, γ_max]

/py/af7/baseline_*        → Frontal izquierdo (igual estructura)
/py/af8/baseline_*        → Frontal derecho (igual estructura)
/py/tp10/baseline_*       → Temporal derecho (igual estructura)
```

### **Promedios de los 4 Canales** (backward compatible)

```
/py/baseline_mu           → [δ_promedio, θ_promedio, α_promedio, β_promedio, γ_promedio]
/py/baseline_sigma        → [σ_promedio, σ_promedio, ...]
/py/baseline_min          → [min_promedio, min_promedio, ...]
/py/baseline_max          → [max_promedio, max_promedio, ...]
```

---

## 📊 Bandas Enviadas (Índices 1-5 convertidos a orden: delta, theta, alpha, beta, gamma)

```
Index 1 → delta   (0.5-4 Hz)
Index 2 → theta   (4-8 Hz)
Index 3 → alpha   (8-13 Hz)
Index 4 → beta    (13-30 Hz)
Index 5 → gamma   (30-45 Hz)
```

---

## 🔄 Cuándo se Envía

### **1. Al Terminar Baseline (una sola vez)**
```python
# En close_baseline_eeg() - Línea ~1425
# Se calcula mu, sigma, min, max de cada banda
# Se envían TODOS los baselines por canal y promedios
```

**Ejemplo de salida en consola:**
```
✨ Calculando baseline MU/SD...

  ✓ delta  : μ=165.5 σ=12.3 min=142.0 max=201.2 (100 muestras)
  ✓ theta  : μ=48.2 σ=4.1 min=38.9 max=62.5
  ...

📤 PROMEDIO - Enviando baseline: ['165.50', '48.20', '28.10', '31.20', '75.80']
📤 PROMEDIO - sigma: ['12.345', '4.123', '3.456', '2.789', '8.234']
📤 PROMEDIO - mínimos: ['142.000', '38.900', '22.500', '25.100', '60.200']
📤 PROMEDIO - máximos: ['201.200', '62.500', '38.900', '45.200', '95.600']

📊 MODO INDIVIDUAL - Calculando baselines por canal...
  📤 TP9: μ=['166.50', '49.20', '28.80', '31.50', '76.20'] σ=['12.456', '4.234', '3.567', '2.890', '8.345']
  📤 AF7: μ=['164.30', '47.20', '27.50', '31.00', '75.40'] σ=['12.234', '4.012', '3.345', '2.678', '8.123']
  📤 AF8: μ=['165.80', '48.10', '28.20', '31.40', '75.90'] σ=['12.456', '4.123', '3.456', '2.789', '8.234']
  📤 TP10: μ=['164.70', '48.30', '28.50', '31.00', '75.60'] σ=['12.345', '4.089', '3.489', '2.800', '8.267']
  📊 Calculando PROMEDIOS de 4 canales...
  📤 PROMEDIO FINAL: μ=['165.33', '48.20', '28.26', '31.23', '75.78'] σ=['12.373', '4.115', '3.459', '2.794', '8.242']
```

### **2. Periódicamente Durante Operación (cada frame después de baseline)**
```python
# En process_eeg_multichannel() - Línea ~925
# Se envían los mismos valores constantemente (sirven como referencia fija)
# Permite que TouchDesigner acceda a baselines en cualquier momento
```

---

## 🎨 Cómo Usar en TouchDesigner

### **Estructura en OSC In CHOP**

```
OSC In 1:
  /py/*/baseline_mu      → Recibe baselines mu por canal + promedio
  /py/*/baseline_sigma   → Recibe baselines sigma por canal + promedio
  /py/*/baseline_min     → Recibe mínimos
  /py/*/baseline_max     → Recibe máximos

OSC In 2:
  /py/*/bands_signed_env → Recibe z-scores normalizados
  /py/*/bands_env        → Recibe envolventes
  /py/*/bands_raw        → Recibe valores RMS crudos
```

### **Ejemplo: Normalizar en TouchDesigner**

```glsl
// En CHOPexec o TOP shader:

// Recibir baseline del canal
baseline_mu = input["/py/tp9/baseline_mu"][0]      // índice 3 = alpha
baseline_sigma = input["/py/tp9/baseline_sigma"][0]

// Recibir valor actual
current_raw = input["/py/tp9/bands_raw"][0]

// Calcular z-score si quieres (aunque ya viene en bands_signed_env)
z_score = (current_raw - baseline_mu) / baseline_sigma

// Mapear a color
hue = (z_score + 3.0) * 60.0  // Rango -3 a +3 → 0 a 360 grados
color = HSVtoRGB(hue, 1.0, 1.0)
```

### **Separación de Modos en TouchDesigner**

```glsl
// Decidir si mostrar individual o promedio basándose en baseline recibido

if (use_individual_channels == 1) {
    // Usar /py/tp9/baseline_mu, /py/af7/baseline_mu, etc.
    // Procesar 4 canales por separado
} else {
    // Usar /py/baseline_mu (promedios)
    // Procesar datos promediados
}
```

---

## 📋 Ejemplo de Valores Reales

```
DESPUÉS DE BASELINE:

OSC Message received:
  Path: /py/tp9/baseline_mu
  Values: [166.5, 49.2, 28.8, 31.5, 76.2]  ← [δ_μ, θ_μ, α_μ, β_μ, γ_μ] para TP9

  Path: /py/tp9/baseline_sigma
  Values: [12.456, 4.234, 3.567, 2.890, 8.345]  ← desviaciones estándar

  Path: /py/baseline_mu  (PROMEDIO DE LOS 4)
  Values: [165.33, 48.20, 28.26, 31.23, 75.78]

DURANTE OPERACIÓN (frame X):

  Path: /py/tp9/bands_raw
  Values: [168.2, 50.1, 29.5, 32.1, 77.3]  ← Valores RMS actuales

  Path: /py/tp9/baseline_mu  (RE-ENVIADO)
  Values: [166.5, 49.2, 28.8, 31.5, 76.2]  ← Mismo valor (referencia fija)

  Path: /py/tp9/bands_signed_env
  Values: [+0.14, +0.21, +0.19, +0.21, +0.12]  ← Z-scores ya calculados
```

---

## ✅ Verificación en TouchDesigner

Abre **Textport** (Ctrl+Shift+T) y verifica que recibes:

```
/py/tp9/baseline_mu → [166.5, 49.2, 28.8, 31.5, 76.2]
/py/af7/baseline_mu → [164.3, 47.2, 27.5, 31.0, 75.4]
/py/af8/baseline_mu → [165.8, 48.1, 28.2, 31.4, 75.9]
/py/tp10/baseline_mu → [164.7, 48.3, 28.5, 31.0, 75.6]
/py/baseline_mu → [165.33, 48.20, 28.26, 31.23, 75.78]  ← Promedio
```

Si ves estos mensajes, **Python está enviando TODOS los baselines correctamente** ✅

---

## 🔧 Debug

Si quieres ver más detalles:

```python
# Habilitar debug mode
Ctrl+D en la consola del script

# Verifica que en process_eeg_multichannel() se envían baselines periódicamente
# Busca en consola líneas como:
# "Error enviando baselines periódicos multicanal:" (si hay error)
```

---

## 📝 Resumen de Cambios

| Función | Cambio |
|---------|--------|
| `close_baseline_eeg()` | Envía baselines por canal + promedios al terminar baseline |
| `process_eeg_multichannel()` | Envía baselines periódicamente durante operación (referencia fija) |
| Rutas OSC | `/py/{canal}/baseline_*` para individuales + `/py/baseline_*` para promedios |
| Modo Individual | Ahora envía TODOS: mu, sigma, min, max por canal |
| Backward Compat | Promedio sigue siendo `/py/baseline_*` como en v24 |

---

**Implementación completada:** ✅  
**Status:** Python envía TODO - TouchDesigner decide cómo usar  
**Próximo:** Implementar separación de modos en TouchDesigner (tu responsabilidad)
