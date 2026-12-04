"""
Module de dépistage de l'effet blouse blanche et de l'hypertension masquée.
Implémente la matrice décisionnelle à 4 cadrans selon les seuils officiels ESH et AHA/ACC.
Respecte strictement les formulations médico-légales imposées (« indicateur de dépistage »,
« à discuter avec votre médecin », sans jamais utiliser le mot « diagnostic »).
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional
from .config import THRESHOLDS_ESH, THRESHOLDS_AHA, LEGAL_NOTICE, DEFAULT_GUIDELINE

@dataclass
class ScreeningResult:
    """Structure du résultat de dépistage clinique."""
    patient_id: str
    guideline: str                   # 'ESH' ou 'AHA'
    # Statuts univariés
    home_systolic_mean: float
    home_diastolic_mean: float
    home_status: str                 # 'NORMAL' ou 'ELEVE'
    office_or_mapa_systolic: float
    office_or_mapa_diastolic: float
    reference_type: str              # 'MAPA_JOUR' ou 'CABINET'
    reference_status: str            # 'NORMAL' ou 'ELEVE'
    # Classification à 4 cadrans
    phenotype_code: str              # 'NORMOTENSION', 'BLOUSE_BLANCHE', 'HYPERTENSION_MASQUEE', 'HYPERTENSION_SOUTENUE'
    phenotype_label: str             # Dénomination clinique en français
    clinical_explanation: str
    # Mentions obligatoires imposées par le cahier des charges
    indicator_title: str             # 'Indicateur de dépistage'
    mandatory_advice: str            # 'À discuter avec votre médecin'
    legal_disclaimer: str

def classify_phenotype(
    home_sys: float,
    home_dia: float,
    ref_sys: float,
    ref_dia: float,
    reference_type: str = "MAPA_JOUR",
    guideline: str = DEFAULT_GUIDELINE,
    patient_id: str = "PATIENT"
) -> ScreeningResult:
    """
    Détermine l'indicateur de dépistage à 4 cadrans (Normotendu, Blouse Blanche,
    Hypertension Masquée, Hypertension Soutenue) en croisant l'automesure à domicile
    avec la mesure de référence (MAPA diurne ou mesure ponctuelle en cabinet).
    """
    thresholds = THRESHOLDS_ESH if guideline.upper() == "ESH" else THRESHOLDS_AHA

    # Seuils Domicile
    th_home_sys = thresholds["home"]["systolic"]
    th_home_dia = thresholds["home"]["diastolic"]

    # Seuils Référence (MAPA Jour ou Cabinet)
    if reference_type.upper() == "CABINET":
        th_ref_sys = thresholds["office"]["systolic"]
        th_ref_dia = thresholds["office"]["diastolic"]
        ref_label = "Cabinet médical"
    else:
        th_ref_sys = thresholds["mapa_day"]["systolic"]
        th_ref_dia = thresholds["mapa_day"]["diastolic"]
        ref_label = "MAPA diurne (de jour)"

    # Évaluation Domicile
    is_home_high = (home_sys >= th_home_sys) or (home_dia >= th_home_dia)
    home_status_str = "ELEVE" if is_home_high else "NORMAL"

    # Évaluation Référence
    is_ref_high = (ref_sys >= th_ref_sys) or (ref_dia >= th_ref_dia)
    ref_status_str = "ELEVE" if is_ref_high else "NORMAL"

    # Matrice à 4 Cadrans
    if not is_home_high and not is_ref_high:
        code = "NORMOTENSION"
        label = "Profil Normotendu"
        explanation = (
            f"Les valeurs moyennes sont normales à la fois à domicile (< {th_home_sys}/{th_home_dia} mmHg) "
            f"et en {ref_label} (< {th_ref_sys}/{th_ref_dia} mmHg). Aucun profil hypertensif n'est suggéré."
        )
    elif not is_home_high and is_ref_high:
        code = "BLOUSE_BLANCHE"
        label = "Effet Blouse Blanche (White-Coat Effect)"
        explanation = (
            f"Les chiffres tensionnels sont élevés en {ref_label} (≥ {th_ref_sys}/{th_ref_dia} mmHg) "
            f"mais se normalisent au repos à domicile (< {th_home_sys}/{th_home_dia} mmHg). "
            "Suggère une possible réaction de stress ou d'alerte lors des mesures supervisées."
        )
    elif is_home_high and not is_ref_high:
        code = "HYPERTENSION_MASQUEE"
        label = "Suspicion d'Hypertension Masquée"
        explanation = (
            f"Les chiffres tensionnels apparaissent normaux en {ref_label} (< {th_ref_sys}/{th_ref_dia} mmHg) "
            f"mais sont élevés lors des mesures répétées à domicile (≥ {th_home_sys}/{th_home_dia} mmHg). "
            "Profil à risque cardiovasculaire souvent sous-estimé."
        )
    else:
        code = "HYPERTENSION_SOUTENUE"
        label = "Hypertension Soutenue (Permanente)"
        explanation = (
            f"Les pressions sont élevées à la fois à domicile (≥ {th_home_sys}/{th_home_dia} mmHg) "
            f"et en {ref_label} (≥ {th_ref_sys}/{th_ref_dia} mmHg)."
        )

    return ScreeningResult(
        patient_id=patient_id,
        guideline=guideline.upper(),
        home_systolic_mean=round(home_sys, 2),
        home_diastolic_mean=round(home_dia, 2),
        home_status=home_status_str,
        office_or_mapa_systolic=round(ref_sys, 2),
        office_or_mapa_diastolic=round(ref_dia, 2),
        reference_type=reference_type,
        reference_status=ref_status_str,
        phenotype_code=code,
        phenotype_label=label,
        clinical_explanation=explanation,
        indicator_title=LEGAL_NOTICE["term_screening"].capitalize(),
        mandatory_advice=LEGAL_NOTICE["term_advice"].capitalize(),
        legal_disclaimer=LEGAL_NOTICE["disclaimer"]
    )
