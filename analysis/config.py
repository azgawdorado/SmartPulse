"""
Configuration et constantes médicales officielles pour BP Tracker (Phase 2).
Sources cliniques : Recommandations ESH (European Society of Hypertension)
et AHA/ACC (American Heart Association / American College of Cardiology).
"""

from typing import Dict, Any

# ==============================================================================
# 1. SEUILS D'HYPERTENSION SELON LES SOCIÉTÉS SAVANTES (en mmHg)
# ==============================================================================
# Recommandations ESH (Société Européenne d'Hypertension)
THRESHOLDS_ESH: Dict[str, Dict[str, int]] = {
    "office": {"systolic": 140, "diastolic": 90},       # En cabinet
    "home": {"systolic": 135, "diastolic": 85},         # Automesure à domicile
    "mapa_24h": {"systolic": 130, "diastolic": 80},     # MAPA moyenne 24h
    "mapa_day": {"systolic": 135, "diastolic": 85},     # MAPA diurne (jour)
    "mapa_night": {"systolic": 120, "diastolic": 70},   # MAPA nocturne (nuit)
}

# Recommandations AHA/ACC (American Heart Association)
THRESHOLDS_AHA: Dict[str, Dict[str, int]] = {
    "office": {"systolic": 130, "diastolic": 80},
    "home": {"systolic": 130, "diastolic": 80},
    "mapa_24h": {"systolic": 125, "diastolic": 75},
    "mapa_day": {"systolic": 130, "diastolic": 80},
    "mapa_night": {"systolic": 110, "diastolic": 65},
}

# Référentiel par défaut utilisé dans l'application
DEFAULT_GUIDELINE = "ESH"

# ==============================================================================
# 2. PLAGES HORAIRES NYCTHÉMÉRALES (MAPA)
# ==============================================================================
# Définition standard des intervalles fixes selon les recommandations ESH/AHA
DAY_START_HOUR = 7    # 07h00 (début de la période de veille / jour)
DAY_END_HOUR = 22     # 22h00 (fin de la période de veille / début nuit)

# ==============================================================================
# 3. SEUILS DE DIPPING NOCTURNE (% de baisse systolique de nuit)
# ==============================================================================
DIPPING_CATEGORIES = {
    "extreme_dipper": {"min": 20.0, "max": float("inf"), "label": "Extreme Dipper", "risk": "Risque d'hypoperfusion cérébrale/ischémique"},
    "normal_dipper": {"min": 10.0, "max": 20.0, "label": "Dipper normal", "risk": "Profil physiologique optimal"},
    "non_dipper": {"min": 0.0, "max": 10.0, "label": "Non-Dipper", "risk": "Sur-risque cardiovasculaire et rénal avéré"},
    "reverse_dipper": {"min": float("-inf"), "max": 0.0, "label": "Reverse Dipper (Riser)", "risk": "Risque cardiovasculaire très élevé (pression de nuit > jour)"},
}

# ==============================================================================
# 4. SEUILS CRITIQUES D'ALERTE ET DÉTECTION D'ANOMALIES
# ==============================================================================
SAFETY_THRESHOLDS = {
    "hypertensive_crisis_sys": 180,  # Urgence hypertensive systolique
    "hypertensive_crisis_dia": 120,  # Urgence hypertensive diastolique
    "severe_hypotension_sys": 90,    # Hypotension sévère systolique
    "severe_hypotension_dia": 60,    # Hypotension sévère diastolique
    "pulse_pressure_pinched": 25,    # Pression pulsée pincée (<25 mmHg)
    "pulse_pressure_wide": 80,       # Pression pulsée élargie (>80 mmHg)
    "sudden_jump_sys": 25,           # Saut brutal systolique entre 2 prises consécutives
    "sudden_jump_dia": 15,           # Saut brutal diastolique
    "morning_surge_warning": 50,     # Pic matinal systolique anormalement élevé (>50 mmHg)
    "z_score_threshold": 2.5,        # Seuil statistique d'outlier explicable
}

# ==============================================================================
# 5. MENTIONS LÉGALES ET DÉONTOLOGIQUES IMPOSÉES
# ==============================================================================
LEGAL_NOTICE: Dict[str, str] = {
    "term_screening": "indicateur de dépistage",
    "term_advice": "à discuter avec votre médecin",
    "prohibited_term": "diagnostic",
    "disclaimer": (
        "AVERTISSEMENT MÉDICAL : Cette application est un outil d'aide au suivi et à la recherche. "
        "Elle ne pose AUCUN diagnostic médical et ne remplace en aucun cas l'évaluation personnalisée "
        "d'un médecin ou d'un cardiologue. Les résultats fournis sont des indicateurs de dépistage "
        "strictement destinés à être discutés avec votre professionnel de santé."
    ),
    "hypertensive_crisis_alert": (
        "ALERTE DE SÉCURITÉ : Une ou plusieurs mesures atteignent un seuil critique "
        "(Systolique ≥ 180 mmHg ou Diastolique ≥ 120 mmHg). Veuillez contacter immédiatement un professionnel "
        "de santé ou un service médical d'urgence si des symptômes sont associés (céphalées, vertiges, essoufflement)."
    )
}
