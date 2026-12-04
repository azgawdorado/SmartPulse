"""
Module d'analyse de la variabilité tensionnelle et du pic matinal (Morning Surge).
Calcule l'écart-type (SD), le coefficient de variation (CV%) et le Morning Blood
Pressure Surge (MBPS - Sleep-trough surge) selon la littérature clinique (ESH / Kario).
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
import numpy as np
import pandas as pd

from .config import SAFETY_THRESHOLDS

@dataclass
class MorningSurgeResult:
    """Résultat de l'analyse du pic matinal."""
    morning_systolic_mean: float
    nocturnal_nadir_systolic: float
    surge_value_mmHg: float
    is_excessive: bool               # True si > 50 mmHg (seuil d'alerte clinique)
    clinical_interpretation: str

@dataclass
class VariabilityReport:
    """Bilan complet de la variabilité tensionnelle."""
    # Automesure domicile (post-jour-1)
    home_sd_systolic: float
    home_sd_diastolic: float
    home_cv_systolic: float          # Coefficient de variation en %
    home_cv_diastolic: float
    home_am_sd_sys: float
    home_pm_sd_sys: float
    # MAPA (si disponible)
    mapa_24h_sd_sys: Optional[float]
    mapa_24h_sd_dia: Optional[float]
    mapa_24h_cv_sys: Optional[float]
    mapa_day_sd_sys: Optional[float]
    mapa_night_sd_sys: Optional[float]
    # Pic matinal
    morning_surge: Optional[MorningSurgeResult]

def compute_variability(
    df_home_filtered: pd.DataFrame,
    df_mapa: Optional[pd.DataFrame] = None
) -> VariabilityReport:
    """
    Calcule tous les indicateurs de variabilité tensionnelle :
    - Écart-type (SD)
    - Coefficient de variation (CV = SD / Moyenne * 100)
    - Pic matinal (Sleep-trough morning surge)
    """
    if df_home_filtered.empty:
        raise ValueError("Le jeu de données domicile filtré est vide.")

    # 1. Variabilité Domicile
    sys_vals = df_home_filtered['systolic'].dropna()
    dia_vals = df_home_filtered['diastolic'].dropna()

    home_sd_sys = float(sys_vals.std(ddof=1)) if len(sys_vals) > 1 else 0.0
    home_sd_dia = float(dia_vals.std(ddof=1)) if len(dia_vals) > 1 else 0.0

    mean_sys = float(sys_vals.mean()) if len(sys_vals) > 0 else 1.0
    mean_dia = float(dia_vals.mean()) if len(dia_vals) > 0 else 1.0

    home_cv_sys = (home_sd_sys / mean_sys) * 100.0 if mean_sys > 0 else 0.0
    home_cv_dia = (home_sd_dia / mean_dia) * 100.0 if mean_dia > 0 else 0.0

    # AM vs PM SD
    am_sys = df_home_filtered[df_home_filtered['period'] == 'AM']['systolic']
    pm_sys = df_home_filtered[df_home_filtered['period'] == 'PM']['systolic']
    home_am_sd = float(am_sys.std(ddof=1)) if len(am_sys) > 1 else 0.0
    home_pm_sd = float(pm_sys.std(ddof=1)) if len(pm_sys) > 1 else 0.0

    # 2. Variabilité MAPA (si fournie)
    mapa_24h_sd_sys = None
    mapa_24h_sd_dia = None
    mapa_24h_cv_sys = None
    mapa_day_sd_sys = None
    mapa_night_sd_sys = None
    morning_surge_res = None

    if df_mapa is not None and not df_mapa.empty:
        m_sys = df_mapa['systolic'].dropna()
        m_dia = df_mapa['diastolic'].dropna()

        mapa_24h_sd_sys = float(m_sys.std(ddof=1)) if len(m_sys) > 1 else 0.0
        mapa_24h_sd_dia = float(m_dia.std(ddof=1)) if len(m_dia) > 1 else 0.0
        m_mean_sys = float(m_sys.mean()) if len(m_sys) > 0 else 1.0
        mapa_24h_cv_sys = (mapa_24h_sd_sys / m_mean_sys) * 100.0 if m_mean_sys > 0 else 0.0

        if 'period_type' in df_mapa.columns:
            day_sys = df_mapa[df_mapa['period_type'] == 'day']['systolic']
            night_sys = df_mapa[df_mapa['period_type'] == 'night']['systolic']
            mapa_day_sd_sys = float(day_sys.std(ddof=1)) if len(day_sys) > 1 else 0.0
            mapa_night_sd_sys = float(night_sys.std(ddof=1)) if len(night_sys) > 1 else 0.0

            # 3. Calcul du Pic Matinal (Sleep-trough Morning Surge)
            # Morning BP = moyenne des mesures MAPA entre 06h00 et 09h00 (ou moyenne AM domicile)
            morning_mapa = df_mapa[df_mapa['hour'].between(6, 9)]['systolic']
            if not morning_mapa.empty:
                morning_bp = float(morning_mapa.mean())
            elif not am_sys.empty:
                morning_bp = float(am_sys.mean())
            else:
                morning_bp = mean_sys

            # Nadir nocturne = moyenne des 3 plus basses mesures de nuit (ou le minimum nocturne)
            if not night_sys.empty:
                lowest_night = night_sys.nsmallest(min(3, len(night_sys)))
                nadir_night = float(lowest_night.mean())
            else:
                nadir_night = morning_bp

            surge_value = max(0.0, morning_bp - nadir_night)
            surge_threshold = SAFETY_THRESHOLDS["morning_surge_warning"]
            is_excessive = surge_value > surge_threshold

            if is_excessive:
                interp = (
                    f"Pic matinal excessif ({round(surge_value, 1)} mmHg > {surge_threshold} mmHg). "
                    "Marqueur clinique d'augmentation du risque cérébrovasculaire et coronaire au réveil."
                )
            else:
                interp = f"Pic matinal dans les limites physiologiques ({round(surge_value, 1)} mmHg ≤ {surge_threshold} mmHg)."

            morning_surge_res = MorningSurgeResult(
                morning_systolic_mean=round(morning_bp, 2),
                nocturnal_nadir_systolic=round(nadir_night, 2),
                surge_value_mmHg=round(surge_value, 2),
                is_excessive=is_excessive,
                clinical_interpretation=interp
            )

    return VariabilityReport(
        home_sd_systolic=round(home_sd_sys, 2),
        home_sd_diastolic=round(home_sd_dia, 2),
        home_cv_systolic=round(home_cv_sys, 2),
        home_cv_diastolic=round(home_cv_dia, 2),
        home_am_sd_sys=round(home_am_sd, 2),
        home_pm_sd_sys=round(home_pm_sd, 2),
        mapa_24h_sd_sys=round(mapa_24h_sd_sys, 2) if mapa_24h_sd_sys is not None else None,
        mapa_24h_sd_dia=round(mapa_24h_sd_dia, 2) if mapa_24h_sd_dia is not None else None,
        mapa_24h_cv_sys=round(mapa_24h_cv_sys, 2) if mapa_24h_cv_sys is not None else None,
        mapa_day_sd_sys=round(mapa_day_sd_sys, 2) if mapa_day_sd_sys is not None else None,
        mapa_night_sd_sys=round(mapa_night_sd_sys, 2) if mapa_night_sd_sys is not None else None,
        morning_surge=morning_surge_res
    )
