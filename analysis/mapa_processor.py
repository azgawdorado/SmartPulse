"""
Module de chargement, validation et analyse des enregistrements MAPA 24h (ABPM).
Calcule les moyennes 24h, Jour (diurne) et Nuit (nocturne), ainsi que le pourcentage
de dipping nocturne et la classification du profil circadien selon l'ESH/AHA.
"""

from dataclasses import dataclass
from typing import Union, List, Dict, Any, Optional
import pandas as pd
import numpy as np

from .config import (
    DAY_START_HOUR,
    DAY_END_HOUR,
    DIPPING_CATEGORIES
)

@dataclass
class DippingProfile:
    """Profil clinique du dipping nocturne."""
    dipping_percentage_sys: float
    dipping_percentage_dia: float
    category_key: str
    category_label: str
    clinical_risk_description: str

@dataclass
class MapaAnalysisResult:
    """Structure des résultats complets de l'analyse MAPA."""
    patient_id: str
    total_readings: int
    day_readings_count: int
    night_readings_count: int
    # Moyennes 24h
    mean_systolic_24h: float
    mean_diastolic_24h: float
    mean_map_24h: float
    mean_pulse_pressure_24h: float
    mean_pulse_24h: float
    # Moyennes Jour (Diurne 07h-22h)
    mean_systolic_day: float
    mean_diastolic_day: float
    mean_map_day: float
    mean_pulse_pressure_day: float
    mean_pulse_day: float
    # Moyennes Nuit (Nocturne 22h-07h)
    mean_systolic_night: float
    mean_diastolic_night: float
    mean_map_night: float
    mean_pulse_pressure_night: float
    mean_pulse_night: float
    # Profil de dipping circadien
    dipping: DippingProfile
    # Données enrichies
    df_mapa: pd.DataFrame

def load_and_validate_mapa_data(source: Union[str, List[Dict[str, Any]], pd.DataFrame]) -> pd.DataFrame:
    """
    Charge et valide un jeu de données MAPA (CSV, liste de dictionnaires ou DataFrame).
    Vérifie la conformité des colonnes et la plausibilité physiologique des mesures.
    """
    if isinstance(source, str):
        df = pd.read_csv(source)
    elif isinstance(source, list):
        df = pd.DataFrame(source)
    elif isinstance(source, pd.DataFrame):
        df = source.copy()
    else:
        raise TypeError("La source MAPA doit être un chemin CSV, une liste de dictionnaires ou un DataFrame Pandas.")

    if df.empty:
        raise ValueError("Le fichier de données MAPA est vide.")

    # Validation des colonnes obligatoires
    required_cols = ['patient_id', 'timestamp', 'systolic', 'diastolic']
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Colonne obligatoire manquante dans les données MAPA : '{col}'")

    # Formatage des types
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['systolic'] = pd.to_numeric(df['systolic'], errors='coerce')
    df['diastolic'] = pd.to_numeric(df['diastolic'], errors='coerce')
    if 'pulse' in df.columns:
        df['pulse'] = pd.to_numeric(df['pulse'], errors='coerce')
    else:
        df['pulse'] = np.nan

    # Tri chronologique
    df = df.sort_values('timestamp').reset_index(drop=True)

    # Validation physiologique stricte
    invalids = df[
        (df['systolic'].isna()) | 
        (df['diastolic'].isna()) | 
        (df['systolic'] <= df['diastolic']) |
        (df['systolic'] < 50) | (df['systolic'] > 300) |
        (df['diastolic'] < 30) | (df['diastolic'] > 200)
    ]
    if not invalids.empty:
        # On supprime les enregistrements physiologiquement aberrants ou corrompus
        df = df.drop(invalids.index).reset_index(drop=True)
        if df.empty:
            raise ValueError("Toutes les mesures MAPA ont été jugées physiologiquement invalides.")

    # Découpage diurne / nocturne (Jour : 07h00 - 22h00 / Nuit : 22h00 - 07h00)
    df['hour'] = df['timestamp'].dt.hour
    df['period_type'] = df['hour'].apply(
        lambda h: 'day' if DAY_START_HOUR <= h < DAY_END_HOUR else 'night'
    )

    # Calculs dérivés
    df['pulse_pressure'] = df['systolic'] - df['diastolic']
    df['map'] = df['diastolic'] + (df['pulse_pressure'] / 3.0)

    return df

def classify_dipping(dipping_percentage: float) -> DippingProfile:
    """
    Détermine la catégorie clinique du dipping nocturne d'après le pourcentage de baisse systolique.
    """
    selected_key = "normal_dipper"
    for cat_key, bounds in DIPPING_CATEGORIES.items():
        if bounds["min"] <= dipping_percentage < bounds["max"]:
            selected_key = cat_key
            break
        elif bounds["max"] == float("inf") and dipping_percentage >= bounds["min"]:
            selected_key = cat_key
            break
        elif bounds["min"] == float("-inf") and dipping_percentage < bounds["max"]:
            selected_key = cat_key
            break

    info = DIPPING_CATEGORIES[selected_key]
    return DippingProfile(
        dipping_percentage_sys=round(dipping_percentage, 2),
        dipping_percentage_dia=0.0, # sera renseigné dans process_mapa
        category_key=selected_key,
        category_label=info["label"],
        clinical_risk_description=info["risk"]
    )

def process_mapa_measurements(source: Union[str, List[Dict[str, Any]], pd.DataFrame]) -> MapaAnalysisResult:
    """
    Effectue l'analyse complète d'un enregistrement MAPA :
    1. Nettoyage et découpage nycthéméral
    2. Calcul des moyennes 24h, jour et nuit
    3. Calcul du statut de dipping nocturne
    """
    df = load_and_validate_mapa_data(source)
    patient_id = str(df['patient_id'].iloc[0])

    # 1. Moyennes 24h globales
    mean_sys_24h = float(df['systolic'].mean())
    mean_dia_24h = float(df['diastolic'].mean())
    mean_map_24h = float(df['map'].mean())
    mean_pp_24h = float(df['pulse_pressure'].mean())
    mean_pulse_24h = float(df['pulse'].mean()) if df['pulse'].notna().any() else 0.0

    # 2. Moyennes Diurnes (Jour : 07h-22h)
    df_day = df[df['period_type'] == 'day']
    if not df_day.empty:
        mean_sys_day = float(df_day['systolic'].mean())
        mean_dia_day = float(df_day['diastolic'].mean())
        mean_map_day = float(df_day['map'].mean())
        mean_pp_day = float(df_day['pulse_pressure'].mean())
        mean_pulse_day = float(df_day['pulse'].mean()) if df_day['pulse'].notna().any() else 0.0
    else:
        mean_sys_day, mean_dia_day, mean_map_day, mean_pp_day, mean_pulse_day = mean_sys_24h, mean_dia_24h, mean_map_24h, mean_pp_24h, mean_pulse_24h

    # 3. Moyennes Nocturnes (Nuit : 22h-07h)
    df_night = df[df['period_type'] == 'night']
    if not df_night.empty:
        mean_sys_night = float(df_night['systolic'].mean())
        mean_dia_night = float(df_night['diastolic'].mean())
        mean_map_night = float(df_night['map'].mean())
        mean_pp_night = float(df_night['pulse_pressure'].mean())
        mean_pulse_night = float(df_night['pulse'].mean()) if df_night['pulse'].notna().any() else 0.0
    else:
        mean_sys_night, mean_dia_night, mean_map_night, mean_pp_night, mean_pulse_night = mean_sys_24h, mean_dia_24h, mean_map_24h, mean_pp_24h, mean_pulse_24h

    # 4. Calcul du Dipping Nocturne : ((Moyenne Jour - Moyenne Nuit) / Moyenne Jour) * 100
    if mean_sys_day > 0:
        dipping_pct_sys = ((mean_sys_day - mean_sys_night) / mean_sys_day) * 100.0
    else:
        dipping_pct_sys = 0.0

    if mean_dia_day > 0:
        dipping_pct_dia = ((mean_dia_day - mean_dia_night) / mean_dia_day) * 100.0
    else:
        dipping_pct_dia = 0.0

    dipping_profile = classify_dipping(dipping_pct_sys)
    dipping_profile.dipping_percentage_dia = round(dipping_pct_dia, 2)

    return MapaAnalysisResult(
        patient_id=patient_id,
        total_readings=len(df),
        day_readings_count=len(df_day),
        night_readings_count=len(df_night),
        mean_systolic_24h=round(mean_sys_24h, 2),
        mean_diastolic_24h=round(mean_dia_24h, 2),
        mean_map_24h=round(mean_map_24h, 2),
        mean_pulse_pressure_24h=round(mean_pp_24h, 2),
        mean_pulse_24h=round(mean_pulse_24h, 2),
        mean_systolic_day=round(mean_sys_day, 2),
        mean_diastolic_day=round(mean_dia_day, 2),
        mean_map_day=round(mean_map_day, 2),
        mean_pulse_pressure_day=round(mean_pp_day, 2),
        mean_pulse_day=round(mean_pulse_day, 2),
        mean_systolic_night=round(mean_sys_night, 2),
        mean_diastolic_night=round(mean_dia_night, 2),
        mean_map_night=round(mean_map_night, 2),
        mean_pulse_pressure_night=round(mean_pp_night, 2),
        mean_pulse_night=round(mean_pulse_night, 2),
        dipping=dipping_profile,
        df_mapa=df
    )
