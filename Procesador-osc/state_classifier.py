#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STATE CLASSIFIER - BIOMECHANICS EEG
Clasificador de estados mentales basado en datos EEG del Muse 2.

Casos de uso:
1. Tiempo real (integrado en py-v26-multichannel.py)
2. Post-procesamiento (análisis de CSVs)
3. Streaming web (con emisión de eventos)

Estados (Opción A - 5 estados):
- TENSIÓN: Beta dominante, alta variabilidad
- UMBRAL: Alpha-Beta balance, variabilidad media
- DISOLUCIÓN: Alpha dominante, Theta ascendente  
- INMERSIÓN: Theta-Alpha balance, baja variabilidad, coherencia alta
- VOID: Delta presente, muy baja variabilidad
"""

import numpy as np
from collections import deque
from typing import Dict, Tuple, Optional, List
from dataclasses import dataclass
import time


@dataclass
class StateFeatures:
    """Características extraídas para clasificación"""
    # Potencia de bandas (Z-Score normalizado)
    delta_power: float
    theta_power: float
    alpha_power: float
    beta_power: float
    gamma_power: float
    
    # Ratios entre bandas
    theta_beta_ratio: float
    alpha_beta_ratio: float
    theta_alpha_ratio: float
    delta_theta_ratio: float
    
    # Dominancia
    dominant_band: str
    dominance_strength: float
    
    # Variabilidad (estabilidad del patrón)
    delta_variability: float
    theta_variability: float
    alpha_variability: float
    beta_variability: float
    gamma_variability: float
    global_variability: float
    
    # Coherencia (sincronía entre canales)
    avg_coherence: float
    
    # Tendencias temporales
    alpha_trend: float
    beta_trend: float
    theta_trend: float
    
    def to_dict(self) -> Dict:
        """Convierte a diccionario para serialización"""
        return {
            'delta_power': self.delta_power,
            'theta_power': self.theta_power,
            'alpha_power': self.alpha_power,
            'beta_power': self.beta_power,
            'gamma_power': self.gamma_power,
            'theta_beta_ratio': self.theta_beta_ratio,
            'alpha_beta_ratio': self.alpha_beta_ratio,
            'theta_alpha_ratio': self.theta_alpha_ratio,
            'dominant_band': self.dominant_band,
            'dominance_strength': self.dominance_strength,
            'global_variability': self.global_variability,
            'avg_coherence': self.avg_coherence,
        }


class StateClassifier:
    """
    Clasificador de estados mentales para EEG.
    
    Uso:
        classifier = StateClassifier(window_size_sec=20, update_rate_sec=5)
        
        # Agregar muestra cada vez que llega nuevo dato EEG
        classifier.add_sample({
            'time_sec': 45.3,
            'delta_env': 3.2,
            'theta_env': 2.8,
            ...
        })
        
        # Verificar si es momento de actualizar
        if classifier.should_update():
            state, confidence, features = classifier.classify()
            print(f"Estado: {state} (confianza: {confidence:.2f})")
    """
    
    # Estados posibles
    STATES = ['TENSIÓN', 'UMBRAL', 'DISOLUCIÓN', 'INMERSIÓN', 'VOID']
    
    # Umbrales recalibrados (basados en análisis de 24 sesiones)
    THRESHOLDS = {
        'beta_high': 4.5,        # P75 de Beta (~4.4)
        'alpha_low': 2.0,        # P25 de Alpha (~2.5)
        'theta_high': 3.5,       # P75 de Theta (~3.6)
        'delta_high': 4.0,       # P75 de Delta (~4.2)
        'var_high': 3.0,         # P75 de variabilidad
        'var_low': 1.5,          # P25 de variabilidad
        'coherence_high': 40,    # Coherencia mínima para estados profundos
        'theta_alpha_balance_min': 0.7,
        'theta_alpha_balance_max': 1.3,
    }
    
    def __init__(
        self, 
        window_size_sec: int = 20,
        update_rate_sec: int = 5,
        smoothing_window: int = 4,
        hysteresis_threshold: float = 0.7
    ):
        """
        Args:
            window_size_sec: Tamaño de ventana temporal para calcular características (segundos)
            update_rate_sec: Recalcular clasificación cada N segundos
            smoothing_window: Número de clasificaciones para suavizado (votación mayoritaria)
            hysteresis_threshold: Confianza mínima para cambiar de estado
        """
        self.window_size_sec = window_size_sec
        self.update_rate_sec = update_rate_sec
        self.smoothing_window = smoothing_window
        self.hysteresis_threshold = hysteresis_threshold
        
        # Buffer de muestras (ventana deslizante)
        self.sample_buffer = deque(maxlen=int(window_size_sec * 1.5))  # 1.5x margen
        
        # Estado actual
        self.current_state: Optional[str] = None
        self.current_confidence: float = 0.0
        self.current_features: Optional[StateFeatures] = None
        
        # Historial para suavizado
        self.state_history = deque(maxlen=smoothing_window)
        
        # Control de timing
        self.last_update_time: Optional[float] = None
        self.last_sample_time: Optional[float] = None
        
        # Estadísticas de sesión
        self.total_samples = 0
        self.state_counts = {state: 0 for state in self.STATES}
    
    def add_sample(self, sample: Dict) -> None:
        """
        Agrega una muestra nueva al buffer.
        
        Args:
            sample: Dict con claves:
                - time_sec: timestamp en segundos
                - delta_env, theta_env, alpha_env, beta_env, gamma_env: envolventes
                - delta_cc, theta_cc, alpha_cc, beta_cc, gamma_cc: coherencias
        """
        self.sample_buffer.append(sample)
        self.last_sample_time = sample.get('time_sec', time.time())
        self.total_samples += 1
    
    def should_update(self) -> bool:
        """
        Verifica si es momento de recalcular el estado.
        
        Returns:
            True si han pasado >= update_rate_sec desde última actualización
        """
        if len(self.sample_buffer) < 3:  # Mínimo 3 muestras
            return False
        
        if self.last_update_time is None:
            return True
        
        if self.last_sample_time is None:
            return False
        
        elapsed = self.last_sample_time - self.last_update_time
        return elapsed >= self.update_rate_sec
    
    def extract_features(self) -> StateFeatures:
        """
        Extrae características de la ventana actual de muestras.
        
        Returns:
            StateFeatures con todas las métricas calculadas
        """
        # Convertir buffer a arrays numpy
        samples = list(self.sample_buffer)
        
        if len(samples) < 3:
            raise ValueError("Insuficientes muestras para extraer características (mínimo: 3)")
        
        # Extraer valores de cada banda
        bands = {
            'delta': np.array([s['delta_env'] for s in samples if 'delta_env' in s]),
            'theta': np.array([s['theta_env'] for s in samples if 'theta_env' in s]),
            'alpha': np.array([s['alpha_env'] for s in samples if 'alpha_env' in s]),
            'beta': np.array([s['beta_env'] for s in samples if 'beta_env' in s]),
            'gamma': np.array([s['gamma_env'] for s in samples if 'gamma_env' in s]),
        }
        
        # 1. POTENCIA PROMEDIO (últimos N segundos)
        powers = {}
        for band, values in bands.items():
            if len(values) > 0:
                powers[f'{band}_power'] = float(np.nanmean(values))
            else:
                powers[f'{band}_power'] = 0.0
        
        # 2. RATIOS ENTRE BANDAS
        theta_beta_ratio = powers['theta_power'] / (powers['beta_power'] + 0.01)
        alpha_beta_ratio = powers['alpha_power'] / (powers['beta_power'] + 0.01)
        theta_alpha_ratio = powers['theta_power'] / (powers['alpha_power'] + 0.01)
        delta_theta_ratio = powers['delta_power'] / (powers['theta_power'] + 0.01)
        
        # 3. DOMINANCIA
        band_powers = {
            'delta': powers['delta_power'],
            'theta': powers['theta_power'],
            'alpha': powers['alpha_power'],
            'beta': powers['beta_power'],
            'gamma': powers['gamma_power'],
        }
        dominant_band = max(band_powers, key=band_powers.get)
        power_sum = sum(band_powers.values()) + 0.01
        dominance_strength = band_powers[dominant_band] / power_sum
        
        # 4. VARIABILIDAD (desviación estándar en ventana)
        variabilities = {}
        for band, values in bands.items():
            if len(values) > 1:
                variabilities[f'{band}_variability'] = float(np.nanstd(values))
            else:
                variabilities[f'{band}_variability'] = 0.0
        
        global_variability = np.mean([
            variabilities['alpha_variability'],
            variabilities['beta_variability'],
            variabilities['theta_variability']
        ])
        
        # 5. COHERENCIA PROMEDIO
        coherences = []
        for band in ['delta', 'theta', 'alpha', 'beta', 'gamma']:
            cc_values = [s.get(f'{band}_cc', 0) for s in samples if f'{band}_cc' in s]
            if cc_values:
                coherences.append(np.nanmean(cc_values))
        
        avg_coherence = float(np.mean(coherences)) if coherences else 0.0
        
        # 6. TENDENCIAS TEMPORALES (slope de regresión lineal)
        def calculate_trend(values):
            if len(values) < 3:
                return 0.0
            x = np.arange(len(values))
            try:
                slope = float(np.polyfit(x, values, 1)[0])
                return slope
            except:
                return 0.0
        
        alpha_trend = calculate_trend(bands['alpha'])
        beta_trend = calculate_trend(bands['beta'])
        theta_trend = calculate_trend(bands['theta'])
        
        return StateFeatures(
            delta_power=powers['delta_power'],
            theta_power=powers['theta_power'],
            alpha_power=powers['alpha_power'],
            beta_power=powers['beta_power'],
            gamma_power=powers['gamma_power'],
            theta_beta_ratio=theta_beta_ratio,
            alpha_beta_ratio=alpha_beta_ratio,
            theta_alpha_ratio=theta_alpha_ratio,
            delta_theta_ratio=delta_theta_ratio,
            dominant_band=dominant_band,
            dominance_strength=dominance_strength,
            delta_variability=variabilities['delta_variability'],
            theta_variability=variabilities['theta_variability'],
            alpha_variability=variabilities['alpha_variability'],
            beta_variability=variabilities['beta_variability'],
            gamma_variability=variabilities['gamma_variability'],
            global_variability=global_variability,
            avg_coherence=avg_coherence,
            alpha_trend=alpha_trend,
            beta_trend=beta_trend,
            theta_trend=theta_trend,
        )
    
    def classify_state_raw(self, features: StateFeatures) -> Tuple[str, float]:
        """
        Clasifica estado basado en características sin suavizado.
        
        Returns:
            (estado, confianza)
        """
        T = self.THRESHOLDS
        
        # Desempacar características
        beta = features.beta_power
        alpha = features.alpha_power
        theta = features.theta_power
        delta = features.delta_power
        var = features.global_variability
        coherence = features.avg_coherence
        theta_alpha_ratio = features.theta_alpha_ratio
        dominant = features.dominant_band
        
        # REGLA 1: VOID (Delta alto + muy baja variabilidad)
        # Prioridad más alta (estados profundos son raros)
        if delta > T['delta_high'] and var < T['var_low']:
            confidence = min(delta / 6.0, 1.0)  # Normalizar a 0-1
            return "VOID", confidence
        
        # REGLA 2: TENSIÓN (Beta alto + baja Alpha + alta variabilidad)
        if beta > T['beta_high'] and alpha < T['alpha_low'] and var > T['var_high']:
            confidence = min(beta / 6.0, 1.0)
            return "TENSIÓN", confidence
        
        # REGLA 3: INMERSIÓN (Balance Theta-Alpha + baja variabilidad + coherencia alta)
        if (T['theta_alpha_balance_min'] < theta_alpha_ratio < T['theta_alpha_balance_max'] and
            var < T['var_low'] + 0.5 and
            coherence > T['coherence_high']):
            confidence = min(coherence / 100.0, 1.0)
            return "INMERSIÓN", confidence
        
        # REGLA 4: DISOLUCIÓN (Alpha dominante + Theta ascendente + variabilidad media-baja)
        if (alpha > 3.0 and  # Alpha por encima de media
            dominant == 'alpha' and
            theta > 2.5 and  # Theta presente
            var < T['var_high']):
            confidence = features.dominance_strength
            return "DISOLUCIÓN", confidence
        
        # REGLA 5: UMBRAL (estado por defecto/intermedio)
        # Balance Alpha-Beta, variabilidad media
        confidence = 0.6  # Confianza moderada para estado neutro
        return "UMBRAL", confidence
    
    def apply_smoothing(self, new_state: str, new_confidence: float) -> Tuple[str, float]:
        """
        Aplica suavizado mediante votación mayoritaria e histéresis.
        
        Args:
            new_state: Estado recién clasificado
            new_confidence: Confianza del nuevo estado
        
        Returns:
            (estado_suavizado, confianza_suavizada)
        """
        # Agregar al historial
        self.state_history.append((new_state, new_confidence))
        
        if len(self.state_history) < 2:
            # Sin historial suficiente, usar estado actual
            return new_state, new_confidence
        
        # HISTÉRESIS: Si el nuevo estado es diferente al actual,
        # requiere confianza alta para cambiar
        if self.current_state and new_state != self.current_state:
            if new_confidence < self.hysteresis_threshold:
                # Confianza insuficiente, mantener estado anterior
                return self.current_state, self.current_confidence * 0.9
        
        # Votación ponderada por confianza
        votes = {}
        for state, conf in self.state_history:
            votes[state] = votes.get(state, 0) + conf
        
        # Estado con mayor peso acumulado
        smoothed_state = max(votes, key=votes.get)
        avg_confidence = votes[smoothed_state] / len(self.state_history)
        
        return smoothed_state, avg_confidence
    
    def classify(self) -> Tuple[str, float, StateFeatures]:
        """
        Clasifica el estado actual (incluye extracción de características y suavizado).
        
        Returns:
            (estado, confianza, características)
        """
        # Extraer características
        features = self.extract_features()
        
        # Clasificar sin suavizado
        raw_state, raw_confidence = self.classify_state_raw(features)
        
        # Aplicar suavizado
        state, confidence = self.apply_smoothing(raw_state, raw_confidence)
        
        # Actualizar estado actual
        self.current_state = state
        self.current_confidence = confidence
        self.current_features = features
        self.last_update_time = self.last_sample_time
        
        # Actualizar conteos
        self.state_counts[state] += 1
        
        return state, confidence, features
    
    def get_state_distribution(self) -> Dict[str, float]:
        """
        Retorna distribución acumulada de estados en la sesión.
        
        Returns:
            Dict {estado: porcentaje}
        """
        total = sum(self.state_counts.values())
        if total == 0:
            return {state: 0.0 for state in self.STATES}
        
        return {
            state: (count / total) * 100
            for state, count in self.state_counts.items()
        }
    
    def reset(self) -> None:
        """Reinicia el clasificador (útil para nueva sesión)"""
        self.sample_buffer.clear()
        self.state_history.clear()
        self.current_state = None
        self.current_confidence = 0.0
        self.current_features = None
        self.last_update_time = None
        self.last_sample_time = None
        self.total_samples = 0
        self.state_counts = {state: 0 for state in self.STATES}
    
    def __repr__(self) -> str:
        return (f"StateClassifier(window={self.window_size_sec}s, "
                f"update={self.update_rate_sec}s, "
                f"state={self.current_state}, "
                f"conf={self.current_confidence:.2f})")


# ============================================================================
# EJEMPLO DE USO
# ============================================================================

if __name__ == "__main__":
    # Crear clasificador
    classifier = StateClassifier(
        window_size_sec=20,
        update_rate_sec=5,
        smoothing_window=4
    )
    
    print("Estado Classifier v1.0")
    print("=" * 50)
    print(f"Ventana: {classifier.window_size_sec}s")
    print(f"Actualización: cada {classifier.update_rate_sec}s")
    print(f"Umbrales recalibrados desde 24 sesiones")
    print()
    
    # Simular muestras entrantes
    import random
    
    print("Simulando 50 muestras...")
    for i in range(50):
        # Simular datos EEG (Z-Scores típicos)
        sample = {
            'time_sec': i * 1.0,
            'delta_env': random.gauss(3.2, 2.0),
            'theta_env': random.gauss(2.8, 1.5),
            'alpha_env': random.gauss(3.6, 2.0),
            'beta_env': random.gauss(3.4, 2.0),
            'gamma_env': random.gauss(2.2, 1.3),
            'delta_cc': random.randint(30, 70),
            'theta_cc': random.randint(30, 70),
            'alpha_cc': random.randint(30, 70),
            'beta_cc': random.randint(30, 70),
            'gamma_cc': random.randint(30, 70),
        }
        
        classifier.add_sample(sample)
        
        # Clasificar cuando corresponda
        if classifier.should_update():
            state, confidence, features = classifier.classify()
            print(f"t={i:3d}s | Estado: {state:12s} | Conf: {confidence:.2f} | "
                  f"α={features.alpha_power:.1f} β={features.beta_power:.1f} "
                  f"θ={features.theta_power:.1f} δ={features.delta_power:.1f}")
    
    print("\n" + "=" * 50)
    print("Distribución de estados:")
    dist = classifier.get_state_distribution()
    for state in classifier.STATES:
        print(f"  {state:12s}: {dist[state]:5.1f}%")
