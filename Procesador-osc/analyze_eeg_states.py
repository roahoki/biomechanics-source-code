#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ANÁLISIS EXPLORATORIO: CLASIFICACIÓN DE ESTADOS EEG
Procesa archivos CSV de registros de meditación para identificar patrones
y calibrar umbrales del clasificador de estados.

Casos de uso:
1. Análisis batch de múltiples sesiones (exploración)
2. Análisis individual de sesión (validación)
3. Calibración de umbrales para clasificador en tiempo real
"""

import os
import glob
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import Dict, List, Tuple
from collections import defaultdict

# Configurar estilo de visualización
sns.set_style("darkgrid")
plt.rcParams['figure.figsize'] = (15, 10)

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

# Directorio de registros de meditación
DATA_DIR = Path(__file__).parent.parent / "registros-meditacion"
OUTPUT_DIR = Path(__file__).parent / "analysis_output"
OUTPUT_DIR.mkdir(exist_ok=True)

# Bandas de frecuencia EEG
BANDS = ['delta', 'theta', 'alpha', 'beta', 'gamma']

# Ventana temporal para calcular características (en segundos)
WINDOW_SIZE = 20  # segundos
STEP_SIZE = 5     # recalcular estado cada 5 segundos

# Parámetros de limpieza de datos (descartar artefactos)
TRIM_START_SECONDS = 30  # Descartar primeros 30s (ajuste de sensor)
MIN_FROZEN_SAMPLES = 10  # Mínimo de muestras idénticas consecutivas para detectar datos congelados
EXTREME_ZSCORE_THRESHOLD = 12.0  # Descartar valores Z-score extremos (artefactos de movimiento)

# ============================================================================
# FUNCIONES DE LIMPIEZA DE DATOS
# ============================================================================

def detect_frozen_data(df: pd.DataFrame, bands: List[str] = BANDS) -> int:
    """
    Detecta el índice donde comienzan los datos congelados al final de la sesión.
    Datos congelados = sensor encendido sin cambios en las lecturas EEG.
    
    Returns:
        Índice donde comienza la sección congelada, o len(df) si no hay datos congelados
    """
    if len(df) < MIN_FROZEN_SAMPLES:
        return len(df)
    
    # Columnas rms de cada banda (valores principales para detección)
    rms_cols = [f'{band}_rms' for band in bands]
    
    # Buscar desde el final hacia atrás
    for i in range(len(df) - MIN_FROZEN_SAMPLES, 0, -1):
        window = df.iloc[i:i + MIN_FROZEN_SAMPLES]
        
        # Verificar si todos los valores rms son idénticos en la ventana
        is_frozen = all(
            window[col].nunique() == 1 for col in rms_cols if col in window.columns
        )
        
        if not is_frozen:
            # Encontramos el último punto con datos variables
            return i + MIN_FROZEN_SAMPLES
    
    return len(df)  # No se encontró sección congelada

def detect_extreme_artifacts(df: pd.DataFrame, bands: List[str] = BANDS) -> np.ndarray:
    """
    Detecta muestras con artefactos extremos (Z-scores anormalmente altos).
    
    Returns:
        Array booleano: True = muestra válida, False = artefacto
    """
    envelope_cols = [f'{band}_Envelope' for band in bands]
    valid_mask = np.ones(len(df), dtype=bool)
    
    for col in envelope_cols:
        if col in df.columns:
            # Marcar como inválidas las muestras con valores extremos
            valid_mask &= (np.abs(df[col]) < EXTREME_ZSCORE_THRESHOLD)
    
    return valid_mask

def clean_session_data(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """
    Limpia datos de sesión eliminando:
    1. Primeros N segundos (ajuste de sensor)
    2. Datos congelados al final (sensor encendido sin uso)
    3. Muestras con artefactos extremos
    
    Returns:
        (df_limpio, estadísticas_limpieza)
    """
    stats = {
        'original_samples': len(df),
        'trimmed_start': 0,
        'trimmed_end': 0,
        'artifacts_removed': 0,
        'final_samples': 0
    }
    
    if len(df) == 0:
        return df, stats
    
    # 1. Eliminar inicio (ajuste de sensor)
    if 'elapsed_time' in df.columns:
        df_trimmed = df[df['elapsed_time'] >= TRIM_START_SECONDS].copy()
        stats['trimmed_start'] = len(df) - len(df_trimmed)
    else:
        df_trimmed = df.copy()
    
    # 2. Detectar y eliminar datos congelados al final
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

# ============================================================================
# FUNCIONES DE CARGA Y PREPROCESAMIENTO
# ============================================================================

def load_session(csv_path: Path) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """
    Carga un archivo CSV de sesión de meditación y limpia artefactos.
    
    Returns:
        (DataFrame limpio, estadísticas de limpieza)
    """
    try:
        df = pd.read_csv(csv_path, comment='#')
        
        # Verificar que tenga las columnas esperadas
        required_cols = ['timestamp', 'time_sec']
        for band in BANDS:
            required_cols.extend([f'{band}_rms', f'{band}_env', f'{band}_cc'])
        
        missing = [col for col in required_cols if col not in df.columns]
        if missing:
            print(f"⚠️  Advertencia: Faltan columnas en {csv_path.name}: {missing}")
            return None, None
        
        # Crear columna elapsed_time para la limpieza
        df['elapsed_time'] = df['time_sec'].values
        
        # Limpiar datos (eliminar artefactos, datos congelados, ajustes iniciales)
        df_clean, clean_stats = clean_session_data(df)
        
        if len(df_clean) == 0:
            print(f"✗ {csv_path.name}: Sin datos válidos después de limpieza")
            return None, None
        
        print(f"✓ {csv_path.name}: "
              f"{clean_stats['original_samples']} → {clean_stats['final_samples']} muestras "
              f"(inicio: -{clean_stats['trimmed_start']}, "
              f"final: -{clean_stats['trimmed_end']}, "
              f"artefactos: -{clean_stats['artifacts_removed']})")
        
        return df_clean, clean_stats
    
    except Exception as e:
        print(f"✗ Error cargando {csv_path.name}: {e}")
        return None, None


def load_all_sessions(data_dir: Path) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Dict[str, int]]]:
    """
    Carga todas las sesiones de meditación del directorio.
    
    Returns:
        (Dict con DataFrames, Dict con estadísticas de limpieza)
    """
    sessions = {}
    clean_stats_all = {}
    csv_files = sorted(data_dir.glob("meditacion_*.csv"))
    
    print(f"\n{'='*60}")
    print(f"Cargando {len(csv_files)} sesiones de meditación...")
    print(f"{'='*60}\n")
    
    for csv_file in csv_files:
        df, stats = load_session(csv_file)
        if df is not None:
            sessions[csv_file.stem] = df
            clean_stats_all[csv_file.stem] = stats
    
    # Estadísticas agregadas de limpieza
    total_original = sum(s['original_samples'] for s in clean_stats_all.values())
    total_final = sum(s['final_samples'] for s in clean_stats_all.values())
    total_removed = total_original - total_final
    
    print(f"\n{'='*60}")
    print(f"✓ Total cargadas: {len(sessions)} sesiones válidas")
    print(f"  Muestras originales: {total_original:,}")
    print(f"  Muestras finales: {total_final:,}")
    print(f"  Descartadas: {total_removed:,} ({100*total_removed/total_original:.1f}%)")
    print(f"{'='*60}\n")
    
    return sessions, clean_stats_all


def extract_baseline_metadata(csv_path: Path) -> Dict:
    """
    Extrae metadata de baseline del header del CSV (comentarios).
    
    Returns:
        Dict con mu, sigma, min, max por banda
    """
    baseline = {}
    
    with open(csv_path, 'r') as f:
        for line in f:
            if not line.startswith('#'):
                break
            
            # Parsear líneas como: # DELTA: μ=200.787 σ=62.701 min=115.466 max=411.237
            for band in BANDS:
                if f'{band.upper()}:' in line:
                    parts = line.split()
                    baseline[band] = {
                        'mu': float(parts[2].split('=')[1]),
                        'sigma': float(parts[3].split('=')[1]),
                        'min': float(parts[4].split('=')[1]),
                        'max': float(parts[5].split('=')[1])
                    }
    
    return baseline


# ============================================================================
# EXTRACCIÓN DE CARACTERÍSTICAS
# ============================================================================

def calculate_ratios(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula ratios clave entre bandas de frecuencia.
    """
    # Usar envelope (normalizado) en lugar de RMS raw para consistencia con sistema en vivo
    df['theta_beta_ratio'] = df['theta_env'] / (df['beta_env'] + 0.01)
    df['alpha_beta_ratio'] = df['alpha_env'] / (df['beta_env'] + 0.01)
    df['theta_alpha_ratio'] = df['theta_env'] / (df['alpha_env'] + 0.01)
    df['delta_theta_ratio'] = df['delta_env'] / (df['theta_env'] + 0.01)
    
    return df


def calculate_dominance(df: pd.DataFrame) -> pd.DataFrame:
    """
    Identifica qué banda es dominante en cada momento.
    """
    # Usar envelope para determinar dominancia
    band_cols = [f'{band}_env' for band in BANDS]
    df['dominant_band'] = df[band_cols].idxmax(axis=1).str.replace('_env', '')
    
    # Fuerza de dominancia (qué tan predominante es la banda dominante)
    power_sum = df[band_cols].sum(axis=1) + 0.01
    max_power = df[band_cols].max(axis=1)
    df['dominance_strength'] = max_power / power_sum
    
    return df


def calculate_variability(df: pd.DataFrame, window_sec: int = 20) -> pd.DataFrame:
    """
    Calcula variabilidad (desviación estándar) de cada banda en ventana deslizante.
    """
    # Calcular cuántas muestras corresponden a la ventana
    # Asumiendo que cada muestra es ~1 segundo (puede variar según time_sec)
    time_diffs = df['time_sec'].diff()
    avg_sample_rate = time_diffs.median()
    window_samples = int(window_sec / avg_sample_rate) if avg_sample_rate > 0 else window_sec
    
    for band in BANDS:
        col = f'{band}_env'
        df[f'{band}_variability'] = df[col].rolling(window=window_samples, min_periods=3).std()
    
    # Variabilidad global (promedio de bandas principales)
    df['global_variability'] = df[[f'{b}_variability' for b in ['alpha', 'beta', 'theta']]].mean(axis=1)
    
    return df


def calculate_trends(df: pd.DataFrame, window_sec: int = 20) -> pd.DataFrame:
    """
    Calcula tendencia (slope) de bandas clave en ventana deslizante.
    """
    time_diffs = df['time_sec'].diff()
    avg_sample_rate = time_diffs.median()
    window_samples = int(window_sec / avg_sample_rate) if avg_sample_rate > 0 else window_sec
    
    def rolling_slope(series):
        """Calcula pendiente de regresión lineal en ventana"""
        x = np.arange(len(series))
        if len(series) < 3:
            return np.nan
        try:
            slope = np.polyfit(x, series, 1)[0]
            return slope
        except:
            return np.nan
    
    for band in ['alpha', 'beta', 'theta']:
        col = f'{band}_env'
        df[f'{band}_trend'] = df[col].rolling(window=window_samples, min_periods=3).apply(rolling_slope, raw=False)
    
    return df


def extract_all_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Pipeline completo de extracción de características.
    """
    df = calculate_ratios(df)
    df = calculate_dominance(df)
    df = calculate_variability(df, window_sec=WINDOW_SIZE)
    df = calculate_trends(df, window_sec=WINDOW_SIZE)
    
    # Coherencia promedio (cross-correlation)
    cc_cols = [f'{band}_cc' for band in BANDS]
    df['avg_coherence'] = df[cc_cols].mean(axis=1)
    
    return df


# ============================================================================
# CLASIFICACIÓN DE ESTADOS (REGLAS PRELIMINARES)
# ============================================================================

def classify_state_rule_based(row: pd.Series) -> Tuple[str, float]:
    """
    Clasifica estado mental basado en reglas empíricas.
    
    5 ESTADOS (Opción A):
    1. TENSIÓN - Beta dominante, alta variabilidad
    2. UMBRAL - Alpha-Beta balance, variabilidad media
    3. DISOLUCIÓN - Alpha dominante, Theta ascendente
    4. INMERSIÓN - Theta-Alpha balance, baja variabilidad, coherencia alta
    5. VOID - Delta presente, muy baja variabilidad
    
    Returns:
        (estado, confianza)
    """
    # Umbrales RECALIBRADOS v4 (enfoque realista):
    # Filosofía: UMBRAL es el estado neutro más común (~40-50%)
    # Estados especiales requieren condiciones CLARAS y EXTREMAS
    # Estadísticas: Delta μ=3.21±2.32, Theta μ=2.83±1.79, Alpha μ=3.64±2.16, Beta μ=3.41±2.27
    
    BETA_VERY_HIGH = 5.0    # P80 de Beta - requiere valores realmente extremos
    ALPHA_VERY_HIGH = 5.5   # P80 de Alpha
    THETA_HIGH = 3.5        # P65 de Theta
    DELTA_VERY_HIGH = 5.5   # P80 de Delta - VOID debe ser MUY raro
    VAR_VERY_HIGH = 3.5     # P80 de variabilidad - señal de activación/tensión
    VAR_VERY_LOW = 1.3      # P20 de variabilidad - señal de calma profunda
    COHERENCE_VERY_HIGH = 60  # Top 10% - coherencia excepcional
    COHERENCE_HIGH = 45     # Top 25%
    BETA_DOMINANCE = 0.75   # Dominancia fuerte
    
    # Acceder a valores
    beta_env = row.get('beta_env', 0) if not pd.isna(row.get('beta_env')) else 0
    alpha_env = row.get('alpha_env', 0) if not pd.isna(row.get('alpha_env')) else 0
    theta_env = row.get('theta_env', 0) if not pd.isna(row.get('theta_env')) else 0
    delta_env = row.get('delta_env', 0) if not pd.isna(row.get('delta_env')) else 0
    gamma_env = row.get('gamma_env', 0) if not pd.isna(row.get('gamma_env')) else 0
    variability = row.get('global_variability', 0) if not pd.isna(row.get('global_variability')) else 0
    coherence = row.get('avg_coherence', 0) if not pd.isna(row.get('avg_coherence')) else 0
    theta_alpha_ratio = row.get('theta_alpha_ratio', 0) if not pd.isna(row.get('theta_alpha_ratio')) else 0
    beta_alpha_ratio = row.get('beta_alpha_ratio', 0) if not pd.isna(row.get('beta_alpha_ratio')) else 0
    dominant = row.get('dominant_band', 'alpha')
    dominance_strength = row.get('dominance_strength', 0.5)
    
    # REGLA 1: TENSIÓN (Beta extremo + variabilidad extrema) - Estado de activación mental
    if (beta_env > BETA_VERY_HIGH and variability > VAR_VERY_HIGH) or \
       (dominant == 'beta' and dominance_strength > BETA_DOMINANCE and variability > 3.0):
        confidence = min(beta_env / 6.0, 1.0)
        return "TENSIÓN", confidence
    
    # REGLA 2: VOID (Delta extremo + variabilidad extremadamente baja) - Estado vacío profundo
    # Condiciones MUY estrictas - esto es realmente raro
    if delta_env > DELTA_VERY_HIGH and variability < VAR_VERY_LOW and coherence > 30:
        confidence = min(delta_env / 7.0, 1.0)
        return "VOID", confidence
    
    # REGLA 3: INMERSIÓN (Coherencia excepcional + balance Theta-Alpha) - Meditación profunda
    if coherence > COHERENCE_VERY_HIGH and \
       0.6 < theta_alpha_ratio < 1.5 and \
       variability < 2.5:
        confidence = coherence / 100.0
        return "INMERSIÓN", confidence
    
    # REGLA 4: DISOLUCIÓN (Alpha muy alto + coherencia alta + calma) - Expansión consciente
    if alpha_env > ALPHA_VERY_HIGH and \
       coherence > COHERENCE_HIGH and \
       variability < 2.5 and \
       theta_env > 2.5:
        confidence = min(alpha_env / 7.0, 1.0)
        return "DISOLUCIÓN", confidence
    
    # REGLA 5: UMBRAL (estado por defecto) - Transición/neutral
    # TODO lo que no es extremo cae aquí (40-60% esperado)
    confidence = 0.5
    return "UMBRAL", confidence


def classify_session(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aplica clasificación de estados a toda la sesión.
    """
    results = df.apply(lambda row: classify_state_rule_based(row), axis=1)
    df['state'] = results.apply(lambda x: x[0])
    df['state_confidence'] = results.apply(lambda x: x[1])
    
    return df


# ============================================================================
# ANÁLISIS ESTADÍSTICO
# ============================================================================

def session_statistics(df: pd.DataFrame) -> Dict:
    """
    Calcula estadísticas descriptivas de una sesión.
    """
    stats = {
        'duration_sec': df['time_sec'].max(),
        'num_samples': len(df),
        'bands': {}
    }
    
    for band in BANDS:
        env_col = f'{band}_env'
        rms_col = f'{band}_rms'
        
        stats['bands'][band] = {
            'env_mean': df[env_col].mean(),
            'env_std': df[env_col].std(),
            'env_min': df[env_col].min(),
            'env_max': df[env_col].max(),
            'env_p25': df[env_col].quantile(0.25),
            'env_p50': df[env_col].quantile(0.50),
            'env_p75': df[env_col].quantile(0.75),
            'rms_mean': df[rms_col].mean(),
            'rms_std': df[rms_col].std(),
        }
    
    return stats


def aggregate_statistics(sessions: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Agrega estadísticas de todas las sesiones.
    """
    all_stats = []
    
    for session_name, df in sessions.items():
        stats = session_statistics(df)
        flat_stats = {'session': session_name, 'duration': stats['duration_sec'], 'samples': stats['num_samples']}
        
        for band in BANDS:
            for metric, value in stats['bands'][band].items():
                flat_stats[f'{band}_{metric}'] = value
        
        all_stats.append(flat_stats)
    
    return pd.DataFrame(all_stats)


def state_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula distribución de estados en una sesión.
    """
    if 'state' not in df.columns:
        return None
    
    state_counts = df['state'].value_counts()
    state_percentages = (state_counts / len(df) * 100).round(2)
    
    return pd.DataFrame({
        'count': state_counts,
        'percentage': state_percentages,
        'avg_confidence': df.groupby('state')['state_confidence'].mean().round(3)
    })


# ============================================================================
# VISUALIZACIONES
# ============================================================================

def plot_session_overview(df: pd.DataFrame, session_name: str, save: bool = True):
    """
    Genera visualización completa de una sesión (4 subplots).
    """
    fig, axes = plt.subplots(4, 1, figsize=(16, 12))
    fig.suptitle(f'Análisis de Sesión: {session_name}', fontsize=16, fontweight='bold')
    
    time = df['time_sec']
    
    # 1. POTENCIA DE BANDAS (Envelope normalizado)
    ax1 = axes[0]
    for band in BANDS:
        ax1.plot(time, df[f'{band}_env'], label=band.upper(), linewidth=1.5, alpha=0.8)
    ax1.set_ylabel('Z-Score (Envelope)', fontsize=11)
    ax1.set_title('Potencia de Bandas EEG (Normalizado)', fontsize=12, fontweight='bold')
    ax1.legend(loc='upper right', ncol=5)
    ax1.grid(True, alpha=0.3)
    ax1.axhline(y=0, color='gray', linestyle='--', linewidth=0.8)
    
    # 2. RATIOS CLAVE
    ax2 = axes[1]
    ax2.plot(time, df['theta_beta_ratio'], label='Theta/Beta', linewidth=1.5, alpha=0.8)
    ax2.plot(time, df['alpha_beta_ratio'], label='Alpha/Beta', linewidth=1.5, alpha=0.8)
    ax2.plot(time, df['theta_alpha_ratio'], label='Theta/Alpha', linewidth=1.5, alpha=0.8)
    ax2.set_ylabel('Ratio', fontsize=11)
    ax2.set_title('Ratios Entre Bandas', fontsize=12, fontweight='bold')
    ax2.legend(loc='upper right')
    ax2.grid(True, alpha=0.3)
    
    # 3. VARIABILIDAD Y COHERENCIA
    ax3 = axes[2]
    ax3_twin = ax3.twinx()
    ax3.plot(time, df['global_variability'], label='Variabilidad Global', color='red', linewidth=1.5, alpha=0.8)
    ax3_twin.plot(time, df['avg_coherence'], label='Coherencia Promedio', color='blue', linewidth=1.5, alpha=0.8)
    ax3.set_ylabel('Variabilidad (std)', fontsize=11, color='red')
    ax3_twin.set_ylabel('Coherencia (%)', fontsize=11, color='blue')
    ax3.set_title('Variabilidad y Coherencia', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    # Combinar leyendas
    lines1, labels1 = ax3.get_legend_handles_labels()
    lines2, labels2 = ax3_twin.get_legend_handles_labels()
    ax3.legend(lines1 + lines2, labels1 + labels2, loc='upper right')
    
    # 4. ESTADOS CLASIFICADOS
    if 'state' in df.columns:
        ax4 = axes[3]
        state_colors = {
            'TENSIÓN': '#ff4444',
            'UMBRAL': '#ffaa44',
            'DISOLUCIÓN': '#44aaff',
            'INMERSIÓN': '#4444ff',
            'VOID': '#aa44ff'
        }
        
        # Pintar regiones según estado
        current_state = None
        start_time = 0
        
        for i, row in df.iterrows():
            if row['state'] != current_state:
                if current_state is not None:
                    ax4.axvspan(start_time, row['time_sec'], alpha=0.3, color=state_colors.get(current_state, 'gray'))
                current_state = row['state']
                start_time = row['time_sec']
        
        # Último estado
        if current_state is not None:
            ax4.axvspan(start_time, df['time_sec'].max(), alpha=0.3, color=state_colors.get(current_state, 'gray'))
        
        # Línea de confianza
        ax4.plot(time, df['state_confidence'], color='black', linewidth=2, label='Confianza')
        ax4.set_ylabel('Confianza', fontsize=11)
        ax4.set_xlabel('Tiempo (segundos)', fontsize=11)
        ax4.set_title('Estados Clasificados', fontsize=12, fontweight='bold')
        ax4.set_ylim(0, 1.1)
        ax4.grid(True, alpha=0.3)
        
        # Leyenda personalizada
        from matplotlib.patches import Patch
        legend_elements = [Patch(facecolor=color, label=state, alpha=0.5) for state, color in state_colors.items()]
        ax4.legend(handles=legend_elements, loc='upper right', ncol=5, fontsize=9)
    
    plt.tight_layout()
    
    if save:
        output_path = OUTPUT_DIR / f"{session_name}_overview.png"
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"✓ Guardado: {output_path.name}")
    
    plt.close()


def plot_aggregate_distributions(sessions: Dict[str, pd.DataFrame], save: bool = True):
    """
    Genera gráficas de distribuciones agregadas de todas las sesiones.
    """
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    fig.suptitle('Distribuciones Agregadas de Todas las Sesiones', fontsize=16, fontweight='bold')
    
    # Concatenar todas las sesiones
    all_data = pd.concat(sessions.values(), ignore_index=True)
    
    # Subplot para cada banda
    for idx, band in enumerate(BANDS):
        row = idx // 3
        col = idx % 3
        ax = axes[row, col]
        
        env_col = f'{band}_env'
        ax.hist(all_data[env_col].dropna(), bins=50, alpha=0.7, color='steelblue', edgecolor='black')
        ax.axvline(all_data[env_col].mean(), color='red', linestyle='--', linewidth=2, label=f'Media: {all_data[env_col].mean():.2f}')
        ax.set_xlabel('Z-Score', fontsize=10)
        ax.set_ylabel('Frecuencia', fontsize=10)
        ax.set_title(f'{band.upper()} - Envelope', fontsize=12, fontweight='bold')
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
    
    # Eliminar subplot vacío
    if len(BANDS) < 6:
        fig.delaxes(axes[1, 2])
    
    plt.tight_layout()
    
    if save:
        output_path = OUTPUT_DIR / "aggregate_distributions.png"
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"✓ Guardado: {output_path.name}")
    
    plt.close()


def plot_state_distribution_pie(df: pd.DataFrame, session_name: str, save: bool = True):
    """
    Genera gráfica de torta con distribución de estados.
    """
    if 'state' not in df.columns:
        return
    
    state_dist = df['state'].value_counts()
    
    colors = {
        'TENSIÓN': '#ff4444',
        'UMBRAL': '#ffaa44',
        'DISOLUCIÓN': '#44aaff',
        'INMERSIÓN': '#4444ff',
        'VOID': '#aa44ff'
    }
    
    fig, ax = plt.subplots(figsize=(10, 8))
    wedges, texts, autotexts = ax.pie(
        state_dist.values, 
        labels=state_dist.index,
        colors=[colors.get(state, 'gray') for state in state_dist.index],
        autopct='%1.1f%%',
        startangle=90,
        textprops={'fontsize': 12, 'fontweight': 'bold'}
    )
    
    ax.set_title(f'Distribución de Estados: {session_name}', fontsize=14, fontweight='bold')
    
    if save:
        output_path = OUTPUT_DIR / f"{session_name}_states_pie.png"
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"✓ Guardado: {output_path.name}")
    
    plt.close()


def plot_ratio_scatter_3d(sessions: Dict[str, pd.DataFrame], save: bool = True):
    """
    Genera scatter plot 3D de ratios clave para identificar clusters.
    """
    from mpl_toolkits.mplot3d import Axes3D
    
    # Concatenar todas las sesiones
    all_data = pd.concat(sessions.values(), ignore_index=True)
    
    # Filtrar datos válidos
    valid_data = all_data[
        (all_data['theta_beta_ratio'].notna()) & 
        (all_data['alpha_beta_ratio'].notna()) & 
        (all_data['global_variability'].notna())
    ]
    
    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, projection='3d')
    
    # Colorear por estado si existe
    if 'state' in valid_data.columns:
        state_colors = {
            'TENSIÓN': '#ff4444',
            'UMBRAL': '#ffaa44',
            'DISOLUCIÓN': '#44aaff',
            'INMERSIÓN': '#4444ff',
            'VOID': '#aa44ff'
        }
        colors = [state_colors.get(state, 'gray') for state in valid_data['state']]
    else:
        colors = 'steelblue'
    
    scatter = ax.scatter(
        valid_data['theta_beta_ratio'],
        valid_data['alpha_beta_ratio'],
        valid_data['global_variability'],
        c=colors,
        alpha=0.6,
        s=20
    )
    
    ax.set_xlabel('Theta/Beta Ratio', fontsize=11)
    ax.set_ylabel('Alpha/Beta Ratio', fontsize=11)
    ax.set_zlabel('Variabilidad Global', fontsize=11)
    ax.set_title('Espacio de Características 3D', fontsize=14, fontweight='bold')
    
    # Leyenda
    if 'state' in valid_data.columns:
        from matplotlib.patches import Patch
        legend_elements = [Patch(facecolor=color, label=state) for state, color in state_colors.items()]
        ax.legend(handles=legend_elements, loc='upper left', fontsize=9)
    
    if save:
        output_path = OUTPUT_DIR / "feature_space_3d.png"
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"✓ Guardado: {output_path.name}")
    
    plt.close()


# ============================================================================
# PIPELINE PRINCIPAL
# ============================================================================

def analyze_single_session(csv_path: Path, visualize: bool = True):
    """
    Analiza una sola sesión de meditación.
    """
    print(f"\n{'='*60}")
    print(f"ANÁLISIS DE SESIÓN: {csv_path.name}")
    print(f"{'='*60}\n")
    
    # Cargar datos
    df, clean_stats = load_session(csv_path)
    if df is None:
        return None
    
    # Extraer características
    print("Extrayendo características...")
    df = extract_all_features(df)
    
    # Clasificar estados
    print("Clasificando estados...")
    df = classify_session(df)
    
    # Estadísticas
    print("\n--- ESTADÍSTICAS DESCRIPTIVAS ---")
    stats = session_statistics(df)
    print(f"Duración: {stats['duration_sec']:.1f} segundos")
    print(f"Muestras: {stats['num_samples']}")
    
    print("\nPotencia de Bandas (Envelope):")
    for band in BANDS:
        band_stats = stats['bands'][band]
        print(f"  {band.upper():6s}: μ={band_stats['env_mean']:6.2f}  σ={band_stats['env_std']:5.2f}  "
              f"[{band_stats['env_min']:6.2f}, {band_stats['env_max']:6.2f}]")
    
    # Distribución de estados
    print("\n--- DISTRIBUCIÓN DE ESTADOS ---")
    state_dist = state_distribution(df)
    if state_dist is not None:
        print(state_dist.to_string())
    
    # Visualizar
    if visualize:
        print("\nGenerando visualizaciones...")
        plot_session_overview(df, csv_path.stem)
        plot_state_distribution_pie(df, csv_path.stem)
    
    return df


def analyze_all_sessions(data_dir: Path, visualize: bool = True):
    """
    Analiza todas las sesiones del directorio y genera estadísticas agregadas.
    """
    print("\n" + "="*70)
    print(" " * 15 + "ANÁLISIS EXPLORATORIO COMPLETO")
    print("="*70 + "\n")
    
    # Cargar todas las sesiones
    sessions, clean_stats = load_all_sessions(data_dir)
    
    if not sessions:
        print("✗ No se encontraron sesiones válidas")
        return
    
    # Procesar cada sesión
    processed_sessions = {}
    for session_name, df in sessions.items():
        print(f"\nProcesando: {session_name}...")
        df = extract_all_features(df)
        df = classify_session(df)
        processed_sessions[session_name] = df
    
    # Estadísticas agregadas
    print("\n" + "="*70)
    print("ESTADÍSTICAS AGREGADAS")
    print("="*70 + "\n")
    
    agg_stats = aggregate_statistics(processed_sessions)
    
    print("Resumen de Sesiones:")
    print(f"Total: {len(processed_sessions)}")
    print(f"Duración promedio: {agg_stats['duration'].mean():.1f}s")
    print(f"Duración total: {agg_stats['duration'].sum():.1f}s ({agg_stats['duration'].sum()/60:.1f} min)")
    
    print("\nEstadísticas por Banda (Envelope):")
    for band in BANDS:
        mean_col = f'{band}_env_mean'
        std_col = f'{band}_env_std'
        print(f"  {band.upper():6s}: μ_global={agg_stats[mean_col].mean():6.2f}  "
              f"σ_global={agg_stats[std_col].mean():5.2f}")
    
    # Distribución global de estados
    print("\n--- DISTRIBUCIÓN GLOBAL DE ESTADOS ---")
    all_states = pd.concat([df[['state', 'state_confidence']] for df in processed_sessions.values()])
    global_state_dist = all_states['state'].value_counts()
    global_state_pct = (global_state_dist / len(all_states) * 100).round(2)
    
    global_dist_df = pd.DataFrame({
        'count': global_state_dist,
        'percentage': global_state_pct
    })
    print(global_dist_df.to_string())
    
    # Visualizaciones agregadas
    if visualize:
        print("\nGenerando visualizaciones agregadas...")
        plot_aggregate_distributions(processed_sessions)
        plot_ratio_scatter_3d(processed_sessions)
    
    # Guardar estadísticas
    stats_path = OUTPUT_DIR / "aggregate_statistics.csv"
    agg_stats.to_csv(stats_path, index=False)
    print(f"\n✓ Estadísticas guardadas: {stats_path.name}")
    
    return processed_sessions


# ============================================================================
# EJECUCIÓN
# ============================================================================

if __name__ == "__main__":
    import sys
    
    print("\n" + "🧠" * 30)
    print(" " * 10 + "BIOMECHANICS EEG STATE ANALYZER")
    print("🧠" * 30 + "\n")
    
    # Verificar que exista el directorio de datos
    if not DATA_DIR.exists():
        print(f"✗ Error: No se encuentra el directorio {DATA_DIR}")
        sys.exit(1)
    
    # Permitir análisis de sesión individual o todas
    if len(sys.argv) > 1:
        # Analizar sesión específica
        session_file = DATA_DIR / sys.argv[1]
        if not session_file.exists():
            print(f"✗ Error: No se encuentra el archivo {session_file}")
            sys.exit(1)
        
        analyze_single_session(session_file, visualize=True)
    else:
        # Analizar todas las sesiones
        analyze_all_sessions(DATA_DIR, visualize=True)
    
    print("\n✅ Análisis completado")
    print(f"📊 Resultados guardados en: {OUTPUT_DIR}")
    print("\n" + "="*70 + "\n")
