"""
Module de traitement et validation des mesures d'automesure à domicile (SBPM).
Applique le protocole d'exclusion du Jour 1 et calcule les moyennes et indicateurs
tout en conservant le DataFrame filtré pour les étapes ultérieures d'analyse.
"""

from dataclasses import dataclass
from typing import Union, List, Dict, Any, Optional
from datetime import date
import pandas as pd
import numpy as np

@dataclass
class HomeAnalysisResult:
    """Structure de résultats pour les mesures à domicile."""
    patient_id: str
    total_raw_readings: int
    day1_excluded_readings: int
    valid_readings_count: int
    day1_date: Optional[date]
    mean_systolic_global: float
    mean_diastolic_global: float
    mean_systolic_am: float
    mean_diastolic_am: float
    mean_systolic_pm: float
    mean_diastolic_pm: float
    mean_map_global: float           # Pression Artérielle Moyenne (PAM)
    mean_pulse_pressure_global: float # Pression Pulsée (PP = SBP - DBP)
    mean_pulse_global: float
    filtered_df: pd.DataFrame        # Données post-jour-1 pour variabilité, anomalies et graphiques

def load_and_validate_home_data(source: Union[str, List[Dict[str, Any]], pd.DataFrame]) -> pd.DataFrame:
    """
    Charge et valide la structure des données d'automesure à domicile.
    Accepte un chemin de fichier CSV, une liste de dictionnaires ou un DataFrame.
    """
    if isinstance(source, str):
        df = pd.read_csv(source)
    elif isinstance(source, list):
        df = pd.DataFrame(source)
    elif isinstance(source, pd.DataFrame):
        df = source.copy()
    else:
        raise TypeError("La source de données doit être un chemin CSV, une liste de dictionnaires ou un DataFrame Pandas.")

    if df.empty:
        raise ValueError("Le jeu de données à domicile est vide.")

    # Validation des colonnes requises selon le schéma du projet
    required_cols = ['patient_id', 'timestamp', 'systolic', 'diastolic']
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Colonne obligatoire manquante dans les données à domicile : '{col}'")

    # Conversion et nettoyage de la date/heure
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['systolic'] = pd.to_numeric(df['systolic'], errors='coerce')
    df['diastolic'] = pd.to_numeric(df['diastolic'], errors='coerce')
    if 'pulse' in df.columns:
        df['pulse'] = pd.to_numeric(df['pulse'], errors='coerce')
    else:
        df['pulse'] = np.nan

    # Déduction automatique de la période (AM / PM) si absente
    if 'period' not in df.columns:
        df['period'] = df['timestamp'].dt.hour.apply(lambda h: 'AM' if h < 14 else 'PM')

    # Tri chronologique systématique
    df = df.sort_values('timestamp').reset_index(drop=True)

    # Calcul de la pression pulsée (PP) et de la pression artérielle moyenne (PAM)
    df['pulse_pressure'] = df['systolic'] - df['diastolic']
    df['map'] = df['diastolic'] + (df['pulse_pressure'] / 3.0)

    return df

def process_home_measurements(source: Union[str, List[Dict[str, Any]], pd.DataFrame]) -> HomeAnalysisResult:
    """
    Applique le protocole clinique officiel :
    1. Validation des données
    2. Exclusion automatique du Jour 1 (règle ESH / RACGP pour éliminer le biais de stress)
    3. Calcul des moyennes globales, matin (AM) et soir (PM)
    4. Renvoi de la structure complète avec le DataFrame filtré.
    """
    df = load_and_validate_home_data(source)
    total_raw = len(df)
    patient_id = str(df['patient_id'].iloc[0]) if 'patient_id' in df.columns else "PATIENT_UNKNOWN"

    # Règle clinique : Identifier la première date du protocole
    first_date = df['timestamp'].dt.date.min()
    
    # Filtrage : On ne conserve que les jours strictement postérieurs au Jour 1
    df_filtered = df[df['timestamp'].dt.date > first_date].copy()
    day1_excluded = total_raw - len(df_filtered)

    if df_filtered.empty:
        raise ValueError(
            f"Toutes les mesures ont été exclues car le protocole ne contient qu'une seule journée ({first_date}). "
            "Le protocole nécessite au moins 2 jours (idéalement 7 jours) pour pouvoir exclure le Jour 1."
        )

    # Calcul des moyennes globales post-jour-1
    mean_sys = float(df_filtered['systolic'].mean())
    mean_dia = float(df_filtered['diastolic'].mean())
    mean_map = float(df_filtered['map'].mean())
    mean_pp = float(df_filtered['pulse_pressure'].mean())
    mean_pulse = float(df_filtered['pulse'].mean()) if df_filtered['pulse'].notna().any() else 0.0

    # Moyennes du matin (AM)
    df_am = df_filtered[df_filtered['period'] == 'AM']
    mean_sys_am = float(df_am['systolic'].mean()) if not df_am.empty else mean_sys
    mean_dia_am = float(df_am['diastolic'].mean()) if not df_am.empty else mean_dia

    # Moyennes du soir (PM)
    df_pm = df_filtered[df_filtered['period'] == 'PM']
    mean_sys_pm = float(df_pm['systolic'].mean()) if not df_pm.empty else mean_sys
    mean_dia_pm = float(df_pm['diastolic'].mean()) if not df_pm.empty else mean_dia

    return HomeAnalysisResult(
        patient_id=patient_id,
        total_raw_readings=total_raw,
        day1_excluded_readings=day1_excluded,
        valid_readings_count=len(df_filtered),
        day1_date=first_date,
        mean_systolic_global=round(mean_sys, 2),
        mean_diastolic_global=round(mean_dia, 2),
        mean_systolic_am=round(mean_sys_am, 2),
        mean_diastolic_am=round(mean_dia_am, 2),
        mean_systolic_pm=round(mean_sys_pm, 2),
        mean_diastolic_pm=round(mean_dia_pm, 2),
        mean_map_global=round(mean_map, 2),
        mean_pulse_pressure_global=round(mean_pp, 2),
        mean_pulse_global=round(mean_pulse, 2),
        filtered_df=df_filtered
    )
