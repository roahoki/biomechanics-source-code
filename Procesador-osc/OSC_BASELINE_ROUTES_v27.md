# 📡 OSC Baseline Routes - v27 Fixed

## ✅ PROBLEMA SOLUCIONADO

**Antes:** `/py/baseline_mu` y `/py/baseline_sd` NO llegaban porque `close_baseline_eeg()` no se llamaba automáticamente.

**Ahora:** 
1. `complete_baseline_phase()` calcula baselines (línea ~1055)
2. Llama a `close_baseline_eeg()` al final (línea ~1140)  
3. `close_baseline_eeg()` envía TODOS los baselines a TouchDesigner

---

## 📤 Rutas OSC Que Se Envían Ahora

### **Al Completar Baseline (una sola vez)**

#### Promedios (array de 5 valores: delta, theta, alpha, beta, gamma)
```
/py/baseline_mu   → [mu_δ, mu_θ, mu_α, mu_β, mu_γ]
/py/baseline_sd   → [σ_δ, σ_θ, σ_α, σ_β, σ_γ]
/py/baseline_min  → [min_δ, min_θ, min_α, min_β, min_γ]
/py/baseline_max  → [max_δ, max_θ, max_α, max_β, max_γ]
```

#### Por Onda Individual (valores únicos)
```
/py/baseline_mu1  → mu_delta (float)
/py/baseline_mu2  → mu_theta (float)
/py/baseline_mu3  → mu_alpha (float)
/py/baseline_mu4  → mu_beta (float)
/py/baseline_mu5  → mu_gamma (float)

/py/baseline_sd1  → sigma_delta (float)
/py/baseline_sd2  → sigma_theta (float)
/py/baseline_sd3  → sigma_alpha (float)
/py/baseline_sd4  → sigma_beta (float)
/py/baseline_sd5  → sigma_gamma (float)
```

#### Por Canal (si modo INDIVIDUAL)
```
/py/tp9/baseline_mu    → [mu_δ, mu_θ, mu_α, mu_β, mu_γ]
/py/tp9/baseline_sd    → [σ_δ, σ_θ, σ_α, σ_β, σ_γ]
/py/tp9/baseline_min   → [min_δ, min_θ, min_α, min_β, min_γ]
/py/tp9/baseline_max   → [max_δ, max_θ, max_α, max_β, max_γ]

(×4 canales: AF7, AF8, TP10)
```

---

### **Durante Operación (cada frame después de baseline)**

#### Bandas Normalizadas por Onda (promedio de 4 canales)
```
/py/bands_signed_env1 → z_score_delta (float: -3 a +3)
/py/bands_signed_env2 → z_score_theta
/py/bands_signed_env3 → z_score_alpha
/py/bands_signed_env4 → z_score_beta
/py/bands_signed_env5 → z_score_gamma
```

#### Baselines Periódicos (referencia fija, igual a baseline completion)
```
/py/baseline_mu1-5    → (periódico, mismo valor que al completar)
/py/baseline_sd1-5    → (periódico, mismo valor que al completar)

/py/tp9/baseline_mu   → (por canal, periódico)
/py/tp9/baseline_sd   → (por canal, periódico)
... (para todos los 4 canales)
```

---

## 🎯 Ejemplo Completo de Secuencia

```
⏱️  BASELINE (10 segundos)
   [████████████████████] 100% ✅
   
📤 close_baseline_eeg() ejecutada automáticamente

📤 /py/baseline_mu   → [165.50, 48.20, 28.10, 31.20, 75.80]
📤 /py/baseline_sd   → [12.34, 4.12, 3.45, 2.78, 8.23]
📤 /py/baseline_min  → [142.00, 38.90, 22.50, 25.10, 60.20]
📤 /py/baseline_max  → [201.20, 62.50, 38.90, 45.20, 95.60]

📤 /py/baseline_mu1  → 165.50 (delta)
📤 /py/baseline_mu2  → 48.20 (theta)
📤 /py/baseline_mu3  → 28.10 (alpha)
📤 /py/baseline_mu4  → 31.20 (beta)
📤 /py/baseline_mu5  → 75.80 (gamma)

📤 /py/baseline_sd1  → 12.34 (delta)
📤 /py/baseline_sd2  → 4.12 (theta)
... etc

(Modo INDIVIDUAL también envía /py/tp9/baseline_*, /py/af7/baseline_*, etc.)

🔄 OPERACIÓN NORMAL
   Cada frame:
   📤 /py/bands_signed_env1 → 0.15 (z-score alpha, promedio)
   📤 /py/bands_signed_env2 → 0.22
   ... 
   (Y periódicamente resend de baselines 1-5)
```

---

## ✅ Verificación en TouchDesigner

Abre **Textport** (Ctrl+Shift+T) y busca:

```
✓ /py/baseline_mu
✓ /py/baseline_sd
✓ /py/baseline_mu1 a /py/baseline_mu5
✓ /py/baseline_sd1 a /py/baseline_sd5
✓ /py/bands_signed_env1 a /py/bands_signed_env5 (durante operación)
```

**Si ves esto, Python está enviando correctamente.** ✅

---

## 📝 Cambios Implementados (v27)

| Cambio | Línea | Descripción |
|--------|-------|-------------|
| Llamada `close_baseline_eeg()` | ~1140 | Se llama automáticamente al completar baseline |
| Reescritura `close_baseline_eeg()` | ~1465 | Envía todos los baselines sin recalcular |
| Cambio de ruta | ~1487 | `/py/baseline_sigma` → `/py/baseline_sd` |
| Baselines por onda | ~1492-1500 | Nuevas rutas `/py/baseline_mu1-5` y `/py/baseline_sd1-5` |
| Bands signed_env por onda | ~950-960 | Nuevas rutas `/py/bands_signed_env1-5` |
| Cambio nomenclatura | ~944 | `/py/baseline_sigma` → `/py/baseline_sd` en periodic send |

---

## 🔧 Debugging

Si aún no recibes baselines:

1. **Verifica que baseline completó:**
   ```
   ✨ Calculando baseline (modo: INDIVIDUAL)...
   ✓ delta  : μ=165.5 σ=12.3 [142.0, 201.2]
   ✓ theta  : μ=48.2 σ=4.1 [38.9, 62.5]
   ...
   ✅ ¡Todos los baselines enviados!
   ```

2. **Verifica en Textport de TD:**
   - Abre Textport
   - Busca `/py/baseline_mu` 
   - Debería ver valores como `[165.50, 48.20, 28.10, 31.20, 75.80]`

3. **Si no aparecen:**
   - Asegúrate que Muse está conectada
   - Verifica que OSC output está a puerto 5002
   - Comprueba que TD está escuchando puerto 5002

---

## 📋 Resumen de Rutas

**Total de nuevas rutas en v27:**
- 4 arrays promedio: `baseline_mu`, `baseline_sd`, `baseline_min`, `baseline_max`
- 10 floats por onda: `baseline_mu1-5`, `baseline_sd1-5`
- 5 floats por onda operativa: `bands_signed_env1-5`
- 16 arrays por canal (4 canales × 4 métricas): `/py/tp9-10/*baseline_*`

**Total: 35+ rutas nuevas comparado con v24** 🚀
