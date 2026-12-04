"""
Module de gestion des données SmartPulse (100% en français)
Gère le stockage des mesures, la génération des profils synthétiques du cahier des charges,
l'exécution du pipeline d'analyse clinique et les exports de recherche anonymisés.
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Tuple, List

# Ajout des chemins vers les modules existants (supporte la racine ou sous-dossier PRV)
WORKSPACE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in [
    os.path.join(WORKSPACE_ROOT, "PRV", "machine learning", "pepsi"),
    os.path.join(WORKSPACE_ROOT, "machine learning", "pepsi"),
    os.path.join(WORKSPACE_ROOT, "PRV", "machine learning", "pepsi", "bp tracker"),
    os.path.join(WORKSPACE_ROOT, "machine learning", "pepsi", "bp tracker"),
    os.path.join(WORKSPACE_ROOT, "PRV", "bp tracker data", "bp tracker"),
    os.path.join(WORKSPACE_ROOT, "bp tracker data", "bp tracker"),
]:
    if os.path.exists(sub) and sub not in sys.path:
        sys.path.append(sub)

from analysis.pipeline import run_patient_analysis, FullPatientAnalysisReport
from analysis.config import DEFAULT_GUIDELINE, LEGAL_NOTICE
from data import generate_home_measurements, generate_mapa_data

DEMO_PROFILES = {
    "normal": {
        "name": "Profil Normotendu",
        "description": "Pression artérielle normale au repos à domicile et lors de l'enregistrement MAPA 24h.",
        "badge": "🟢 Normotendu"
    },
    "hypertendu": {
        "name": "Hypertension Soutenue",
        "description": "Pression artérielle élevée en continu à domicile et lors de la MAPA ambulatoire 24h.",
        "badge": "🔴 Hypertension Soutenue"
    },
    "blouse_blanche": {
        "name": "Effet Blouse Blanche",
        "description": "Tension élevée en milieu médical ou au cabinet, mais se normalisant au repos à la maison.",
        "badge": "🟡 Effet Blouse Blanche"
    },
    "masquee": {
        "name": "Hypertension Masquée",
        "description": "Pression normale en cabinet médical, mais durablement élevée au domicile.",
        "badge": "🟠 Hypertension Masquée"
    }
}

def create_initial_patient_dataset(profile: str = "normal", days: int = 7) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Génère un protocole de suivi sur 7 jours et une MAPA 24h selon le profil clinique."""
    patient_id = f"PAT_{profile.upper()}"
    df_home = generate_home_measurements(patient_id, profile, days=days)
    df_mapa = generate_mapa_data(patient_id, profile)
    
    # Formatage date
    df_home['timestamp'] = pd.to_datetime(df_home['timestamp'])
    df_mapa['timestamp'] = pd.to_datetime(df_mapa['timestamp'])
    
    return df_home, df_mapa

def add_single_home_reading(
    df_home: pd.DataFrame,
    patient_id: str,
    timestamp: datetime,
    systolic: int,
    diastolic: int,
    pulse: int,
    period: str,
    session_id: str,
    context_flags: str = "repos_respecté"
) -> pd.DataFrame:
    """Ajoute un relevé de tension dans le tableau du patient."""
    new_entry = {
        "patient_id": patient_id,
        "timestamp": pd.to_datetime(timestamp),
        "systolic": int(systolic),
        "diastolic": int(diastolic),
        "pulse": int(pulse),
        "session_id": session_id,
        "period": period,
        "context_flags": context_flags
    }
    df_new = pd.concat([df_home, pd.DataFrame([new_entry])], ignore_index=True)
    df_new['timestamp'] = pd.to_datetime(df_new['timestamp'])
    return df_new.sort_values("timestamp").reset_index(drop=True)

def execute_clinical_analysis(
    df_home: pd.DataFrame,
    df_mapa: Optional[pd.DataFrame] = None,
    office_bp: Optional[Dict[str, float]] = None,
    guideline: str = "ESH"
) -> Optional[FullPatientAnalysisReport]:
    """Exécute l'analyse clinique officielle (règles ESH / AHA)."""
    if df_home is None or df_home.empty:
        return None
    try:
        report = run_patient_analysis(
            home_data=df_home,
            mapa_data=df_mapa,
            office_bp=office_bp,
            guideline=guideline
        )
        return report
    except Exception as e:
        print(f"Erreur lors de l'analyse clinique : {e}")
        return None

def generate_anonymized_research_export(df: pd.DataFrame) -> pd.DataFrame:
    """
    Crée un fichier anonymisé conforme au cahier des charges :
    - Pseudonymisation de l'identifiant patient par hachage
    - Jours relatifs pour préserver le rythme nycthéméral sans divulguer de date calendaire
    - Drapeau de consentement pour la recherche
    """
    if df.empty:
        return df
    
    df_anon = df.copy()
    df_anon['patient_id'] = "RECH_" + df_anon['patient_id'].astype(str).apply(lambda x: str(abs(hash(x)) % 100000).zfill(5))
    
    if 'timestamp' in df_anon.columns:
        min_ts = df_anon['timestamp'].min()
        df_anon['jour_relatif'] = (df_anon['timestamp'] - min_ts).dt.days + 1
        df_anon['heure_de_mesure'] = df_anon['timestamp'].dt.strftime("%H:%M:%S")
        df_anon = df_anon.drop(columns=['timestamp'])
        
    df_anon['consentement_recherche'] = True
    return df_anon
