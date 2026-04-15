#!/usr/bin/env python3
"""
Análisis detallado de cada sesión individual:
- Limpieza de datos (qué se descartó y por qué)
- Distribución de estados por sesión
"""

import os
import pandas as pd
import numpy as np
from pathlib import Path
from collections import defaultdict

# Configuración
DATA_DIR = Path(__file__).parent.parent / "registros-meditacion"
BANDS = ['delta', 'theta', 'alpha', 'beta', 'gamma']

# Parámetros de limpieza
TRIM_START_SECONDS = 30
MIN_FROZEN_SAMPLES = 10
EXTREME_ZSCORE_THRESHOLD = 12.0

# Umbrales de clasificación v4
BETA_VERY_HIGH = 5.0
ALPHA_VERY_HIGH = 5.5
THETA_HIGH = 3.5
DELTA_VERY_HIGH = 5.5
VAR_VERY_HIGH = 3.5
VAR_VERY_LOW = 1.3
COHERENCE_VERY_HIGH = 60
COHERENCE_HIGH = 45

def detect_frozen_data(df, bands=BANDS):
    """Detecta datos congelados al final"""
    if len(df) < MIN_FROZEN_SAMPLES:
        return len(df)
    
    rms_cols = [f'{band}_rms' for band in bands]
    
    for i in range(len(df) - MIN_FROZEN_SAMPLES, 0, -1):
        window = df.iloc[i:i + MIN_FROZEN_SAMPLES]
        is_frozen = all(
            window[col].nunique() == 1 for col in rms_cols if col in window.columns
        )
        if not is_frozen:
            return i + MIN_FROZEN_SAMPLES
    
    return len(df)

def detect_extreme_artifacts(df, bands=BANDS):
    """Detecta artefactos extremos"""
    envelope_cols = [f'{band}_env' for band in bands]
    valid_mask = np.ones(len(df), dtype=bool)
    
    for col in envelope_cols:
        if col in df.columns:
            valid_mask &= (np.abs(df[col]) < EXTREME_ZSCORE_THRESHOLD)
    
    return valid_mask

def clean_session_data(df):
    """Limpia datos de sesión"""
    stats = {
        'original_samples': len(df),
        'trimmed_start': 0,
        'trimmed_end': 0,
        'artifacts_removed': 0,
        'final_samples': 0
    }
    
    if len(df) == 0:
        return df, stats
    
    # 1. Eliminar inicio
    if 'elapsed_time' in df.columns:
        df_trimmed = df[df['elapsed_time'] >= TRIM_START_SECONDS].copy()
        stats['trimmed_start'] = len(df) - len(df_trimmed)
    else:
        df_trimmed = df.copy()
    
    # 2. Detectar y eliminar datos congelados
    frozen_idx = detect_frozen_data(df_trimmed)
    if frozen_idx < len(df_trimmed):
        samples_before = len(df_trimmed)
        df_trimmed = df_trimmed.iloc[:frozen_idx].copy()
        stats['trimmed_end'] = samples_before - len(df_trimmed)
    
    # 3. Eliminar artefactos extremos
    valid_mask = detect_extreme_artifacts(df_trimmed)
    df_clean = df_trimmed[valid_mask].copy()
    stats['artifacts_removed'] = len(df_trimmed) - len(df_clean)
    
    stats['final_samples'] = len(df_clean)
    
    return df_clean, stats

def calculate_features(df):
    """Calcula features para clasificación"""
    env_cols = [f'{band}_env' for band in BANDS]
    cc_cols = [f'{band}_cc' for band in BANDS]
    
    # Variabilidad global
    df['variability'] = df[env_cols].std(axis=1)
    
    # Coherencia promedio
    df['avg_coherence'] = df[cc_cols].mean(axis=1)
    
    # Ratios
    df['theta_alpha_ratio'] = df['theta_env'] / (df['alpha_env'] + 0.01)
    df['beta_alpha_ratio'] = df['beta_env'] / (df['alpha_env'] + 0.01)
    
    # Banda dominante
    df['dominant_band'] = df[env_cols].idxmax(axis=1).str.replace('_env', '')
    
    return df

def classify_state(row):
    """Clasifica estado según reglas v4"""
    beta_env = row.get('beta_env', 0) if not pd.isna(row.get('beta_env')) else 0
    alpha_env = row.get('alpha_env', 0) if not pd.isna(row.get('alpha_env')) else 0
    theta_env = row.get('theta_env', 0) if not pd.isna(row.get('theta_env')) else 0
    delta_env = row.get('delta_env', 0) if not pd.isna(row.get('delta_env')) else 0
    variability = row.get('variability', 0) if not pd.isna(row.get('variability')) else 0
    coherence = row.get('avg_coherence', 0) if not pd.isna(row.get('avg_coherence')) else 0
    theta_alpha_ratio = row.get('theta_alpha_ratio', 0) if not pd.isna(row.get('theta_alpha_ratio')) else 0
    beta_alpha_ratio = row.get('beta_alpha_ratio', 0) if not pd.isna(row.get('beta_alpha_ratio')) else 0
    dominant = row.get('dominant_band', 'alpha')
    
    # REGLA 1: TENSIÓN
    if (beta_env > BETA_VERY_HIGH and variability > VAR_VERY_HIGH) or \
       (dominant == 'beta' and variability > 3.0):
        return "TENSIÓN"
    
    # REGLA 2: VOID
    if delta_env > DELTA_VERY_HIGH and variability < VAR_VERY_LOW and coherence > 30:
        return "VOID"
    
    # REGLA 3: INMERSIÓN
    if coherence > COHERENCE_VERY_HIGH and \
       0.6 < theta_alpha_ratio < 1.5 and \
       variability < 2.5:
        return "INMERSIÓN"
    
    # REGLA 4: DISOLUCIÓN
    if alpha_env > ALPHA_VERY_HIGH and \
       coherence > COHERENCE_HIGH and \
       variability < 2.5 and \
       theta_env > 2.5:
        return "DISOLUCIÓN"
    
    # REGLA 5: UMBRAL
    return "UMBRAL"

def analyze_session(csv_path):
    """Analiza una sesión individual"""
    try:
        # Cargar datos
        df = pd.read_csv(csv_path, comment='#')
        
        # Verificar columnas requeridas
        required_cols = ['timestamp', 'time_sec']
        for band in BANDS:
            required_cols.extend([f'{band}_rms', f'{band}_env', f'{band}_cc'])
        
        missing = [col for col in required_cols if col not in df.columns]
        if missing:
            return {
                'filename': csv_path.name,
                'status': 'ERROR',
                'reason': f'Columnas faltantes: {missing[:3]}...',
                'original_samples': len(df),
                'final_samples': 0,
                'trimmed_start': 0,
                'trimmed_end': 0,
                'artifacts': 0,
                'duration_min': 0,
                'states': {}
            }
        
        # Crear columna elapsed_time
        df['elapsed_time'] = df['time_sec'].values
        
        # Limpiar datos
        df_clean, clean_stats = clean_session_data(df)
        
        if len(df_clean) == 0:
            return {
                'filename': csv_path.name,
                'status': 'EMPTY',
                'reason': 'Sin datos válidos después de limpieza',
                'original_samples': clean_stats['original_samples'],
                'final_samples': 0,
                'trimmed_start': clean_stats['trimmed_start'],
                'trimmed_end': clean_stats['trimmed_end'],
                'artifacts': clean_stats['artifacts_removed'],
                'duration_min': 0,
                'states': {}
            }
        
        # Calcular features
        df_clean = calculate_features(df_clean)
        
        # Clasificar estados
        df_clean['state'] = df_clean.apply(classify_state, axis=1)
        
        # Calcular distribución de estados
        state_counts = df_clean['state'].value_counts()
        state_percentages = (state_counts / len(df_clean) * 100).to_dict()
        
        # Rellenar estados faltantes con 0
        all_states = ['TENSIÓN', 'UMBRAL', 'DISOLUCIÓN', 'INMERSIÓN', 'VOID']
        for state in all_states:
            if state not in state_percentages:
                state_percentages[state] = 0.0
        
        return {
            'filename': csv_path.name,
            'status': 'OK',
            'reason': '',
            'original_samples': clean_stats['original_samples'],
            'final_samples': clean_stats['final_samples'],
            'trimmed_start': clean_stats['trimmed_start'],
            'trimmed_end': clean_stats['trimmed_end'],
            'artifacts': clean_stats['artifacts_removed'],
            'duration_min': df_clean['time_sec'].max() / 60,
            'states': state_percentages
        }
        
    except Exception as e:
        return {
            'filename': csv_path.name,
            'status': 'ERROR',
            'reason': str(e),
            'original_samples': 0,
            'final_samples': 0,
            'trimmed_start': 0,
            'trimmed_end': 0,
            'artifacts': 0,
            'duration_min': 0,
            'states': {}
        }

def main():
    print("="*100)
    print("ANÁLISIS DETALLADO POR SESIÓN DE MEDITACIÓN")
    print("="*100)
    print()
    
    csv_files = sorted(DATA_DIR.glob("meditacion_*.csv"))
    results = []
    
    for csv_file in csv_files:
        result = analyze_session(csv_file)
        results.append(result)
    
    # Crear DataFrame con resultados
    df_results = pd.DataFrame(results)
    
    # Expandir columna de estados
    states_df = pd.json_normalize(df_results['states'])
    states_df.columns = [f'state_{col}' for col in states_df.columns]
    
    df_final = pd.concat([df_results.drop('states', axis=1), states_df], axis=1)
    
    # Guardar a CSV
    output_path = Path(__file__).parent / "analysis_output" / "sessions_detail.csv"
    df_final.to_csv(output_path, index=False)
    print(f"✓ Guardado: {output_path}")
    
    # Imprimir tabla resumida
    print("\n" + "="*100)
    print("TABLA RESUMEN DE LIMPIEZA DE DATOS")
    print("="*100)
    print()
    print(f"{'Sesión':<35} {'Estado':<8} {'Original':>8} {'Final':>8} {'Descartado':>10} {'Inicio':>7} {'Final':>7} {'Artef':>6}")
    print("-"*100)
    
    for _, row in df_final.iterrows():
        descartado = row['original_samples'] - row['final_samples']
        pct_descartado = (descartado / row['original_samples'] * 100) if row['original_samples'] > 0 else 0
        
        print(f"{row['filename']:<35} {row['status']:<8} {row['original_samples']:>8} {row['final_samples']:>8} "
              f"{descartado:>7} ({pct_descartado:>4.1f}%) {row['trimmed_start']:>7} {row['trimmed_end']:>7} {row['artifacts']:>6}")
    
    # Imprimir distribución de estados por sesión
    print("\n" + "="*100)
    print("DISTRIBUCIÓN DE ESTADOS POR SESIÓN (%)")
    print("="*100)
    print()
    print(f"{'Sesión':<35} {'Dur(min)':>8} {'TENSIÓN':>9} {'UMBRAL':>9} {'DISOLUC':>9} {'INMERSIÓN':>9} {'VOID':>9}")
    print("-"*100)
    
    for _, row in df_final.iterrows():
        if row['status'] == 'OK':
            print(f"{row['filename']:<35} {row['duration_min']:>8.1f} "
                  f"{row.get('state_TENSIÓN', 0):>8.2f}% "
                  f"{row.get('state_UMBRAL', 0):>8.2f}% "
                  f"{row.get('state_DISOLUCIÓN', 0):>8.2f}% "
                  f"{row.get('state_INMERSIÓN', 0):>8.2f}% "
                  f"{row.get('state_VOID', 0):>8.2f}%")
    
    # Estadísticas globales
    print("\n" + "="*100)
    print("ESTADÍSTICAS GLOBALES")
    print("="*100)
    
    total_ok = (df_final['status'] == 'OK').sum()
    total_error = (df_final['status'] == 'ERROR').sum()
    total_empty = (df_final['status'] == 'EMPTY').sum()
    
    print(f"\nTotal sesiones: {len(df_final)}")
    print(f"  ✓ Válidas: {total_ok}")
    print(f"  ⚠ Vacías después de limpieza: {total_empty}")
    print(f"  ✗ Error (columnas faltantes): {total_error}")
    
    valid_sessions = df_final[df_final['status'] == 'OK']
    if len(valid_sessions) > 0:
        total_original = valid_sessions['original_samples'].sum()
        total_final = valid_sessions['final_samples'].sum()
        total_discarded = total_original - total_final
        
        print(f"\nMuestras totales:")
        print(f"  Original: {total_original:,}")
        print(f"  Final: {total_final:,}")
        print(f"  Descartadas: {total_discarded:,} ({100*total_discarded/total_original:.1f}%)")
        
        print(f"\nRazones de descarte:")
        print(f"  Inicio (ajuste sensor): {valid_sessions['trimmed_start'].sum():,}")
        print(f"  Final (sensor sin uso): {valid_sessions['trimmed_end'].sum():,}")
        print(f"  Artefactos extremos: {valid_sessions['artifacts'].sum():,}")
        
        print(f"\nDuración total de meditación: {valid_sessions['duration_min'].sum():.1f} minutos ({valid_sessions['duration_min'].sum()/60:.1f} horas)")
        
        # Distribución global de estados
        print("\nDistribución global de estados:")
        global_tension = valid_sessions['state_TENSIÓN'].mean() if 'state_TENSIÓN' in valid_sessions else 0
        global_umbral = valid_sessions['state_UMBRAL'].mean() if 'state_UMBRAL' in valid_sessions else 0
        global_disolucion = valid_sessions['state_DISOLUCIÓN'].mean() if 'state_DISOLUCIÓN' in valid_sessions else 0
        global_inmersion = valid_sessions['state_INMERSIÓN'].mean() if 'state_INMERSIÓN' in valid_sessions else 0
        global_void = valid_sessions['state_VOID'].mean() if 'state_VOID' in valid_sessions else 0
        
        print(f"  TENSIÓN:    {global_tension:>6.2f}%")
        print(f"  UMBRAL:     {global_umbral:>6.2f}%")
        print(f"  DISOLUCIÓN: {global_disolucion:>6.2f}%")
        print(f"  INMERSIÓN:  {global_inmersion:>6.2f}%")
        print(f"  VOID:       {global_void:>6.2f}%")

if __name__ == '__main__':
    main()
