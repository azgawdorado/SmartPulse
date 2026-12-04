"""
Module de comparaison entre les mesures d'automesure à domicile et la MAPA.
Calcule les deltas de pression, prépare les statistiques de concordance et de Bland-Altman,
et formule l'interprétation comparative pour l'équipe clinique et l'interface utilisateur.
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd

from .home_processor import HomeAnalysisResult
from .mapa_processor import MapaAnalysisResult

@dataclass
class BlandAltmanStats:
    """Statistiques d'agrément de Bland-Altman."""
    bias: float                       # Différence moyenne (Biais)
    sd_diff: float                    # Écart-type des différences
    upper_limit: float                # Limite supérieure (+1.96 SD)
    lower_limit: float                # Limite inférieure (-1.96 SD)
    points_count: int
    points_data: List[Dict[str, float]] # Données prêtes pour le tracé graphique dans Streamlit

@dataclass
class ComparisonResult:
    """Résultat complet de la comparaison Domicile vs MAPA."""
    patient_id: str
    # Différences par rapport à la MAPA diurne (de jour, référence clinique)
    delta_systolic_vs_day: float
    delta_diastolic_vs_day: float
    # Différences par rapport à la MAPA 24h globale
    delta_systolic_vs_24h: float
    delta_diastolic_vs_24h: float
    # Différences par rapport à la MAPA nocturne
    delta_systolic_vs_night: float
    delta_diastolic_vs_night: float
    # Bilan de concordance
    concordance_level: str            # 'excellente', 'modérée', 'discordante'
    clinical_summary: str
    bland_altman_systolic: Optional[BlandAltmanStats]

def compute_bland_altman(series_home: pd.Series, series_mapa: pd.Series) -> BlandAltmanStats:
    """
    Calcule les métriques de Bland-Altman entre deux séries appariées.
    """
    # Alignement sur la longueur commune minimale
    n = min(len(series_home), len(series_mapa))
    if n < 3:
        # Pas assez de points pour un calcul statistique fiable
        return BlandAltmanStats(
            bias=0.0,
            sd_diff=0.0,
            upper_limit=0.0,
            lower_limit=0.0,
            points_count=n,
            points_data=[]
        )

    h_vals = series_home.iloc[:n].to_numpy(dtype=float)
    m_vals = series_mapa.iloc[:n].to_numpy(dtype=float)

    diffs = h_vals - m_vals
    means = (h_vals + m_vals) / 2.0

    bias = float(np.mean(diffs))
    sd_diff = float(np.std(diffs, ddof=1)) if n > 1 else 0.0
    upper_limit = bias + 1.96 * sd_diff
    lower_limit = bias - 1.96 * sd_diff

    points_data = [
        {"mean": round(float(means[i]), 2), "difference": round(float(diffs[i]), 2)}
        for i in range(n)
    ]

    return BlandAltmanStats(
        bias=round(bias, 2),
        sd_diff=round(sd_diff, 2),
        upper_limit=round(upper_limit, 2),
        lower_limit=round(lower_limit, 2),
        points_count=n,
        points_data=points_data
    )

def compare_home_vs_mapa(home_res: HomeAnalysisResult, mapa_res: MapaAnalysisResult) -> ComparisonResult:
    """
    Compare les moyennes du protocole à domicile avec celles de la MAPA 24h.
    """
    # 1. Calcul des deltas (Domicile - MAPA)
    delta_sys_day = home_res.mean_systolic_global - mapa_res.mean_systolic_day
    delta_dia_day = home_res.mean_diastolic_global - mapa_res.mean_diastolic_day

    delta_sys_24h = home_res.mean_systolic_global - mapa_res.mean_systolic_24h
    delta_dia_24h = home_res.mean_diastolic_global - mapa_res.mean_diastolic_24h

    delta_sys_night = home_res.mean_systolic_global - mapa_res.mean_systolic_night
    delta_dia_night = home_res.mean_diastolic_global - mapa_res.mean_diastolic_night

    # 2. Évaluation clinique de la concordance (écart de référence diurne)
    abs_delta_sys = abs(delta_sys_day)
    if abs_delta_sys <= 5.0:
        concordance = "excellente"
        summary = "Excellente concordance (< 5 mmHg d'écart) entre l'automesure à domicile et la MAPA diurne."
    elif abs_delta_sys <= 10.0:
        concordance = "modérée"
        summary = f"Concordance modérée (écart de {abs_delta_sys:.1f} mmHg). Les mesures sont cohérentes dans l'ensemble."
    else:
        concordance = "discordante"
        if delta_sys_day < -10.0:
            summary = (
                f"Discordance notable : la MAPA de jour est plus élevée de {abs(delta_sys_day):.1f} mmHg que le domicile "
                "(profil évocateur d'une réaction d'alerte en milieu médical ou au port du brassard)."
            )
        else:
            summary = (
                f"Discordance notable : la tension à domicile est plus élevée de {delta_sys_day:.1f} mmHg que la MAPA de jour "
                "(profil évocateur d'une hypertension masquée à confirmer)."
            )

    # 3. Statistiques de Bland-Altman sur les mesures
    home_sys = home_res.filtered_df['systolic'].dropna()
    mapa_day_sys = mapa_res.df_mapa[mapa_res.df_mapa['period_type'] == 'day']['systolic'].dropna()
    ba_stats = compute_bland_altman(home_sys, mapa_day_sys)

    return ComparisonResult(
        patient_id=home_res.patient_id,
        delta_systolic_vs_day=round(delta_sys_day, 2),
        delta_diastolic_vs_day=round(delta_dia_day, 2),
        delta_systolic_vs_24h=round(delta_sys_24h, 2),
        delta_diastolic_vs_24h=round(delta_dia_24h, 2),
        delta_systolic_vs_night=round(delta_sys_night, 2),
        delta_diastolic_vs_night=round(delta_dia_night, 2),
        concordance_level=concordance,
        clinical_summary=summary,
        bland_altman_systolic=ba_stats
    )
