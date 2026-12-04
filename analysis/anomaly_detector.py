"""
Module de détection d'anomalies explicable et de calcul du score de qualité des données.
Repère les mesures aberrantes, les sauts brutaux et les crises hypertensives,
avec une justification clinique en clair pour chaque événement détecté.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np

from .config import SAFETY_THRESHOLDS, LEGAL_NOTICE

@dataclass
class AnomalyEvent:
    """Description détaillée et explicable d'une anomalie détectée."""
    index: int
    timestamp: str
    systolic: int
    diastolic: int
    pulse: Optional[int]
    anomaly_type: str                # 'CRISE_HYPERTENSIVE', 'HYPOTENSION_SEVERE', 'SAUT_BRUTAL', 'PRESSION_PULSEE', 'OUTLIER_STATISTIQUE'
    severity: str                    # 'CRITIQUE', 'ALERTE', 'ATTENTION'
    explanation: str                 # Texte explicatif clair en langage naturel

@dataclass
class QualityScoreResult:
    """Score de qualité des données sur 100 points."""
    overall_score: int               # Score global sur 100
    completeness_score: int          # /40 (mesures attendues vs réalisées)
    spacing_score: int               # /25 (espacement ~1 min respecté)
    digit_preference_score: int      # /15 (arrondis suspects aux multiples de 10)
    plausibility_score: int          # /20 (absence de valeurs physiologiquement impossibles)
    adherence_grade: str             # 'Excellente', 'Bonne', 'Moyenne', 'Insuffisante'
    feedback_notes: List[str]

def detect_anomalies(df: pd.DataFrame, source_label: str = "Domicile") -> List[AnomalyEvent]:
    """
    Examine chaque mesure et repère les anomalies selon des critères explicables :
    1. Crise hypertensive (urgence médicale immédiate)
    2. Hypotension marquée
    3. Saut brutal entre 2 mesures consécutives d'une même session
    4. Pression pulsée anormale (pincée <25 ou élargie >80)
    5. Valeur statistique atypique (Z-score > 2.5)
    """
    if df.empty or 'systolic' not in df.columns or 'diastolic' not in df.columns:
        return []

    anomalies: List[AnomalyEvent] = []
    sys_mean = df['systolic'].mean()
    sys_std = df['systolic'].std(ddof=1) if len(df) > 1 else 0.0

    # Tri par horodatage pour détecter les sauts consécutifs
    df_sorted = df.sort_values('timestamp').reset_index(drop=True)

    prev_row = None
    for idx, row in df_sorted.iterrows():
        sys_val = int(row['systolic'])
        dia_val = int(row['diastolic'])
        pulse_val = int(row['pulse']) if ('pulse' in row and pd.notna(row['pulse'])) else None
        ts_str = str(row['timestamp'])
        pp = sys_val - dia_val

        # 1. CRISE HYPERTENSIVE
        if sys_val >= SAFETY_THRESHOLDS["hypertensive_crisis_sys"] or dia_val >= SAFETY_THRESHOLDS["hypertensive_crisis_dia"]:
            anomalies.append(AnomalyEvent(
                index=idx,
                timestamp=ts_str,
                systolic=sys_val,
                diastolic=dia_val,
                pulse=pulse_val,
                anomaly_type="CRISE_HYPERTENSIVE",
                severity="CRITIQUE",
                explanation=(
                    f"Valeur critique ({sys_val}/{dia_val} mmHg) atteignant le seuil d'urgence hypertensive "
                    f"(≥ {SAFETY_THRESHOLDS['hypertensive_crisis_sys']}/{SAFETY_THRESHOLDS['hypertensive_crisis_dia']} mmHg). "
                    "Consulter d'urgence un médecin."
                )
            ))

        # 2. HYPOTENSION SÉVÈRE
        elif sys_val < SAFETY_THRESHOLDS["severe_hypotension_sys"] or dia_val < SAFETY_THRESHOLDS["severe_hypotension_dia"]:
            anomalies.append(AnomalyEvent(
                index=idx,
                timestamp=ts_str,
                systolic=sys_val,
                diastolic=dia_val,
                pulse=pulse_val,
                anomaly_type="HYPOTENSION_SEVERE",
                severity="ALERTE",
                explanation=(
                    f"Tension très basse ({sys_val}/{dia_val} mmHg), inférieure aux seuils de sécurité "
                    f"(< {SAFETY_THRESHOLDS['severe_hypotension_sys']}/{SAFETY_THRESHOLDS['severe_hypotension_dia']} mmHg). "
                    "Risque potentiel de vertiges ou lipothymie."
                )
            ))

        # 3. PRESSION PULSÉE ABERRANTE (PP = SBP - DBP)
        if pp < SAFETY_THRESHOLDS["pulse_pressure_pinched"]:
            anomalies.append(AnomalyEvent(
                index=idx,
                timestamp=ts_str,
                systolic=sys_val,
                diastolic=dia_val,
                pulse=pulse_val,
                anomaly_type="PRESSION_PULSEE_PINCEE",
                severity="ATTENTION",
                explanation=f"Pression pulsée anormalement pincée (PP = {pp} mmHg < {SAFETY_THRESHOLDS['pulse_pressure_pinched']} mmHg)."
            ))
        elif pp > SAFETY_THRESHOLDS["pulse_pressure_wide"]:
            anomalies.append(AnomalyEvent(
                index=idx,
                timestamp=ts_str,
                systolic=sys_val,
                diastolic=dia_val,
                pulse=pulse_val,
                anomaly_type="PRESSION_PULSEE_ELARGIE",
                severity="ATTENTION",
                explanation=f"Pression pulsée fortement élargie (PP = {pp} mmHg > {SAFETY_THRESHOLDS['pulse_pressure_wide']} mmHg), traduisant une rigidité artérielle importante."
            ))

        # 4. SAUT BRUTAL ENTRE DEUX MESURES RAPPROCHÉES
        if prev_row is not None:
            time_diff = (row['timestamp'] - prev_row['timestamp']).total_seconds()
            # Si les mesures sont espacées de moins de 10 minutes (ex: même session)
            if 0 < time_diff <= 600:
                delta_s = abs(sys_val - int(prev_row['systolic']))
                delta_d = abs(dia_val - int(prev_row['diastolic']))
                if delta_s >= SAFETY_THRESHOLDS["sudden_jump_sys"] or delta_d >= SAFETY_THRESHOLDS["sudden_jump_dia"]:
                    anomalies.append(AnomalyEvent(
                        index=idx,
                        timestamp=ts_str,
                        systolic=sys_val,
                        diastolic=dia_val,
                        pulse=pulse_val,
                        anomaly_type="SAUT_BRUTAL",
                        severity="ALERTE",
                        explanation=(
                            f"Variation brutale de {delta_s} mmHg systolique (ou {delta_d} mmHg diastolique) en {int(time_diff)}s. "
                            "Possible artéfact de mesure, mouvement ou manque de repos préalable de 5 minutes."
                        )
                    ))

        # 5. OUTLIER STATISTIQUE EXPLICABLE (Z-score)
        if sys_std > 0:
            z_score = abs(sys_val - sys_mean) / sys_std
            if z_score >= SAFETY_THRESHOLDS["z_score_threshold"]:
                anomalies.append(AnomalyEvent(
                    index=idx,
                    timestamp=ts_str,
                    systolic=sys_val,
                    diastolic=dia_val,
                    pulse=pulse_val,
                    anomaly_type="OUTLIER_STATISTIQUE",
                    severity="ATTENTION",
                    explanation=(
                        f"Valeur systolique de {sys_val} mmHg s'éloigne notablement du profil habituel "
                        f"(Z-score = {z_score:.2f} > {SAFETY_THRESHOLDS['z_score_threshold']})."
                    )
                ))

        prev_row = row

    return anomalies

def compute_quality_score(df_home: pd.DataFrame, expected_days: int = 7) -> QualityScoreResult:
    """
    Calcule le score de qualité des données sur 100 points :
    - Complétude (/40)
    - Espacement conforme (/25)
    - Préférence de chiffres / arrondis (/15)
    - Plausibilité physiologique (/20)
    """
    notes: List[str] = []
    if df_home.empty:
        return QualityScoreResult(0, 0, 0, 0, 0, "Insuffisante", ["Aucune donnée fournie."])

    # 1. Complétude (40 pts)
    # Protocole standard : 2 sessions par jour * 2 mesures = 4 mesures / jour
    target_count = expected_days * 4
    actual_count = len(df_home)
    completeness_ratio = min(1.0, actual_count / target_count)
    score_comp = int(round(completeness_ratio * 40))
    if actual_count < target_count:
        notes.append(f"Mesures incomplètes : {actual_count}/{target_count} attendues.")
    else:
        notes.append("Protocole de suivi complet (100% des mesures attendues).")

    # 2. Espacement (~1 min entre mesures d'une session) (25 pts)
    score_spacing = 25
    df_sorted = df_home.sort_values('timestamp').reset_index(drop=True)
    bad_spacing_count = 0
    for i in range(1, len(df_sorted)):
        diff_sec = (df_sorted['timestamp'].iloc[i] - df_sorted['timestamp'].iloc[i-1]).total_seconds()
        # Si moins de 30s ou si espacement anormal en cours de session (< 45s)
        if 0 < diff_sec < 45:
            bad_spacing_count += 1
    if bad_spacing_count > 0:
        penalty = min(25, bad_spacing_count * 5)
        score_spacing -= penalty
        notes.append(f"{bad_spacing_count} mesure(s) réalisée(s) trop rapidement (< 45s d'intervalle).")
    else:
        notes.append("Intervalles de repos entre mesures consécutives respectés.")

    # 3. Préférence de chiffres (arrondis abusifs à 0 ou 5) (15 pts)
    # Dans les vraies mesures automatisées, les chiffres ne tombent pas systématiquement sur des dizaines
    multiples_of_10 = (df_home['systolic'] % 10 == 0).sum() + (df_home['diastolic'] % 10 == 0).sum()
    total_nums = len(df_home) * 2
    pct_10 = (multiples_of_10 / total_nums) if total_nums > 0 else 0
    score_digits = 15
    if pct_10 > 0.60:
        score_digits = 5
        notes.append("Forte suspicion d'arrondi manuel ou de préférence de chiffres (terminaisons par 0 excessives).")
    elif pct_10 > 0.40:
        score_digits = 10
        notes.append("Légère préférence de chiffres observée.")
    else:
        notes.append("Distribution des terminaisons de chiffres naturelle et non biaisée.")

    # 4. Plausibilité physiologique (20 pts)
    score_plausibility = 20
    impossibles = df_home[(df_home['systolic'] <= df_home['diastolic']) | (df_home['systolic'] > 280) | (df_home['diastolic'] < 30)]
    if not impossibles.empty:
        score_plausibility = 0
        notes.append(f"{len(impossibles)} mesure(s) physiologiquement impossible(s) détectée(s).")
    else:
        notes.append("Toutes les mesures sont physiologiquement cohérentes.")

    total_score = score_comp + score_spacing + score_digits + score_plausibility
    if total_score >= 85:
        grade = "Excellente"
    elif total_score >= 70:
        grade = "Bonne"
    elif total_score >= 50:
        grade = "Moyenne"
    else:
        grade = "Insuffisante"

    return QualityScoreResult(
        overall_score=total_score,
        completeness_score=score_comp,
        spacing_score=score_spacing,
        digit_preference_score=score_digits,
        plausibility_score=score_plausibility,
        adherence_grade=grade,
        feedback_notes=notes
    )
