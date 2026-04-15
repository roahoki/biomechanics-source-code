#!/usr/bin/env python3
"""Script rápido para diagnosticar por qué VOID domina"""

import pandas as pd
import numpy as np
from pathlib import Path

# Cargar sesión SIN limitar filas
csv = Path('../registros-meditacion/meditacion_20251211_020651.csv')  # La más larga
df = pd.read_csv(csv, comment='#')

# Filtrar solo muestras con datos válidos (no baseline)
df = df[df['time_sec'] > 30].copy()  # Descartar primeros 30s

print(f'Total muestras válidas: {len(df)}')

# Calcular variabilidad
bands = ['delta', 'theta', 'alpha', 'beta', 'gamma']
env_cols = [f'{band}_env' for band in bands]
df['variability'] = df[env_cols].std(axis=1)
df['avg_coherence'] = df[[f'{b}_cc' for b in bands]].mean(axis=1)

print('\n=== PERCENTILES DE FEATURES ===')
for col in ['delta_env', 'alpha_env', 'beta_env', 'variability']:
    if df[col].std() > 0:
        print(f'{col:15s}: P10={df[col].quantile(0.1):5.2f} P20={df[col].quantile(0.2):5.2f} P50={df[col].quantile(0.5):5.2f} P80={df[col].quantile(0.8):5.2f} P90={df[col].quantile(0.9):5.2f} P95={df[col].quantile(0.95):5.2f}')

if df['avg_coherence'].std() > 0:
    print(f'{"avg_coherence":15s}: P10={df["avg_coherence"].quantile(0.1):5.1f} P20={df["avg_coherence"].quantile(0.2):5.1f} P50={df["avg_coherence"].quantile(0.5):5.1f} P80={df["avg_coherence"].quantile(0.8):5.1f} P90={df["avg_coherence"].quantile(0.9):5.1f}')

print('\n=== CONDICIONES VOID (delta > 5.5 AND var < 1.3 AND coh > 30) ===')
c1 = df['delta_env'] > 5.5
c2 = df['variability'] < 1.3
c3 = df['avg_coherence'] > 30
print(f'Delta > 5.5:     {c1.sum():4d} ({100*c1.mean():5.1f}%)')
print(f'Variab < 1.3:    {c2.sum():4d} ({100*c2.mean():5.1f}%)')
print(f'Coherence > 30:  {c3.sum():4d} ({100*c3.mean():5.1f}%)')
print(f'LAS 3:           {(c1&c2&c3).sum():4d} ({100*(c1&c2&c3).mean():5.1f}%)')

print('\n=== REALIDAD DE MEDITACIÓN ===')
print(f'Delta > 3.0:      {(df["delta_env"] > 3.0).sum():5d} ({100*(df["delta_env"] > 3.0).mean():5.1f}%)')
print(f'Variab < 2.0:     {(df["variability"] < 2.0).sum():5d} ({100*(df["variability"] < 2.0).mean():5.1f}%)')
print(f'Ambas:            {((df["delta_env"] > 3.0) & (df["variability"] < 2.0)).sum():5d} ({100*((df["delta_env"] > 3.0) & (df["variability"] < 2.0)).mean():5.1f}%)')

print('\n→ CONCLUSIÓN: Delta alto + baja variabilidad caracteriza la meditación en general')
print('→ VOID debe ser un estado AÚN MÁS EXTREMO (delta > P90, var < P10)')

