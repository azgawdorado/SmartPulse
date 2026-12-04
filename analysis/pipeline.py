"""
Pipeline d'orchestration unifié pour l'analyse complète d'un patient (Phase 2).
Sert de façade principale pour le membre 3 (Interface Streamlit & Générateur PDF ReportLab).
Combine le traitement domicile, l'analyse MAPA, la variabilité, la détection d'anomalies,
le score de qualité et la matrice de dépistage à 4 cadrans.
"""

from dataclasses import dataclass, asdict
from typing import Union, List, Dict, Any, Optional
import pandas as pd

from .config import DEFAULT_GUIDELINE, LEGAL_NOTICE, SAFETY_THRESHOLDS
from .home_processor import process_home_measurements, HomeAnalysisResult
from .mapa_processor import process_mapa_measurements, MapaAnalysisResult
from .variability import compute_variability, VariabilityReport
from .comparison import compare_home_vs_mapa, ComparisonResult
from .anomaly_detector import detect_anomalies, compute_quality_score, AnomalyEvent, QualityScoreResult
from .screening import classify_phenotype, ScreeningResult

@dataclass
class FullPatientAnalysisReport:
    """Rapport d'analyse global prêt à l'emploi pour l'interface et le PDF."""
    patient_id: str
    guideline: str
    has_critical_crisis_alert: bool
    safety_message: Optional[str]
    legal_disclaimer: str
    home: HomeAnalysisResult
    mapa: Optional[MapaAnalysisResult]
    variability: VariabilityReport
    comparison: Optional[ComparisonResult]
    anomalies: List[AnomalyEvent]
    quality_score: QualityScoreResult
    screening: ScreeningResult

    def to_dict(self) -> Dict[str, Any]:
        """Convertit l'ensemble des résultats en dictionnaire sérialisable."""
        data = {
            "patient_id": self.patient_id,
            "guideline": self.guideline,
            "has_critical_crisis_alert": self.has_critical_crisis_alert,
            "safety_message": self.safety_message,
            "legal_disclaimer": self.legal_disclaimer,
            "home": {
                "total_raw": self.home.total_raw_readings,
                "day1_excluded": self.home.day1_excluded_readings,
                "valid_count": self.home.valid_readings_count,
                "mean_sys_global": self.home.mean_systolic_global,
                "mean_dia_global": self.home.mean_diastolic_global,
                "mean_sys_am": self.home.mean_systolic_am,
                "mean_dia_am": self.home.mean_diastolic_am,
                "mean_sys_pm": self.home.mean_systolic_pm,
                "mean_dia_pm": self.home.mean_diastolic_pm,
                "mean_map": self.home.mean_map_global,
                "mean_pp": self.home.mean_pulse_pressure_global,
                "mean_pulse": self.home.mean_pulse_global
            },
            "variability": {
                "home_sd_sys": self.variability.home_sd_systolic,
                "home_sd_dia": self.variability.home_sd_diastolic,
                "home_cv_sys": self.variability.home_cv_systolic,
                "home_cv_dia": self.variability.home_cv_diastolic,
                "morning_surge": asdict(self.variability.morning_surge) if self.variability.morning_surge else None
            },
            "anomalies_count": len(self.anomalies),
            "anomalies": [asdict(a) for a in self.anomalies],
            "quality_score": asdict(self.quality_score),
            "screening": asdict(self.screening)
        }
        if self.mapa is not None:
            data["mapa"] = {
                "total_readings": self.mapa.total_readings,
                "mean_sys_24h": self.mapa.mean_systolic_24h,
                "mean_dia_24h": self.mapa.mean_diastolic_24h,
                "mean_sys_day": self.mapa.mean_systolic_day,
                "mean_dia_day": self.mapa.mean_diastolic_day,
                "mean_sys_night": self.mapa.mean_systolic_night,
                "mean_dia_night": self.mapa.mean_diastolic_night,
                "dipping": asdict(self.mapa.dipping)
            }
        if self.comparison is not None:
            data["comparison"] = {
                "delta_sys_vs_day": self.comparison.delta_systolic_vs_day,
                "delta_dia_vs_day": self.comparison.delta_diastolic_vs_day,
                "concordance_level": self.comparison.concordance_level,
                "clinical_summary": self.comparison.clinical_summary,
                "bland_altman": asdict(self.comparison.bland_altman_systolic) if self.comparison.bland_altman_systolic else None
            }
        return data

def run_patient_analysis(
    home_data: Union[str, List[Dict[str, Any]], pd.DataFrame],
    mapa_data: Optional[Union[str, List[Dict[str, Any]], pd.DataFrame]] = None,
    office_bp: Optional[Dict[str, float]] = None,
    guideline: str = DEFAULT_GUIDELINE
) -> FullPatientAnalysisReport:
    """
    Point d'entrée principal pour exécuter l'ensemble de l'analyse clinique.
    
    Paramètres :
    - home_data : Relevés d'automesure à domicile (bruts, le jour 1 sera exclu automatiquement).
    - mapa_data : Relevés MAPA 24h (optionnel).
    - office_bp : Mesure ponctuelle en cabinet {'systolic': 140, 'diastolic': 90} (optionnel si MAPA fournie).
    - guideline : 'ESH' (par défaut) ou 'AHA'.
    """
    # 1. Analyse des mesures à domicile
    home_res = process_home_measurements(home_data)
    patient_id = home_res.patient_id

    # 2. Analyse MAPA (si disponible)
    mapa_res = None
    df_mapa_clean = None
    if mapa_data is not None:
        mapa_res = process_mapa_measurements(mapa_data)
        df_mapa_clean = mapa_res.df_mapa

    # 3. Calcul de la variabilité et pic matinal
    var_res = compute_variability(
        df_home_filtered=home_res.filtered_df,
        df_mapa=df_mapa_clean
    )

    # 4. Comparaison Domicile vs MAPA (si MAPA fournie)
    comp_res = None
    if mapa_res is not None:
        comp_res = compare_home_vs_mapa(home_res, mapa_res)

    # 5. Détection d'anomalies sur les mesures à domicile et calcul du score de qualité
    anomalies = detect_anomalies(home_res.filtered_df, source_label="Domicile")
    quality_res = compute_quality_score(home_res.filtered_df)

    # Vérification d'alerte critique immédiate (crise hypertensive)
    has_crisis = any(a.anomaly_type == "CRISE_HYPERTENSIVE" for a in anomalies)
    safety_msg = LEGAL_NOTICE["hypertensive_crisis_alert"] if has_crisis else None

    # 6. Indicateur de dépistage à 4 cadrans (Normotendu, Blouse Blanche, Masquée, Soutenue)
    if mapa_res is not None:
        # Priorité à la MAPA de jour comme mesure de référence clinique
        screening_res = classify_phenotype(
            home_sys=home_res.mean_systolic_global,
            home_dia=home_res.mean_diastolic_global,
            ref_sys=mapa_res.mean_systolic_day,
            ref_dia=mapa_res.mean_diastolic_day,
            reference_type="MAPA_JOUR",
            guideline=guideline,
            patient_id=patient_id
        )
    elif office_bp is not None:
        screening_res = classify_phenotype(
            home_sys=home_res.mean_systolic_global,
            home_dia=home_res.mean_diastolic_global,
            ref_sys=office_bp.get("systolic", 120.0),
            ref_dia=office_bp.get("diastolic", 80.0),
            reference_type="CABINET",
            guideline=guideline,
            patient_id=patient_id
        )
    else:
        # Si ni MAPA ni cabinet n'est renseigné, on compare le domicile aux seuils standards
        screening_res = classify_phenotype(
            home_sys=home_res.mean_systolic_global,
            home_dia=home_res.mean_diastolic_global,
            ref_sys=home_res.mean_systolic_global,
            ref_dia=home_res.mean_diastolic_global,
            reference_type="DOMICILE_SEUL",
            guideline=guideline,
            patient_id=patient_id
        )

    return FullPatientAnalysisReport(
        patient_id=patient_id,
        guideline=guideline.upper(),
        has_critical_crisis_alert=has_crisis,
        safety_message=safety_msg,
        legal_disclaimer=LEGAL_NOTICE["disclaimer"],
        home=home_res,
        mapa=mapa_res,
        variability=var_res,
        comparison=comp_res,
        anomalies=anomalies,
        quality_score=quality_res,
        screening=screening_res
    )
