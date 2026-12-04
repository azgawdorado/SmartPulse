"""
Suite de tests unitaires automatisés (pytest) pour le module d'analyse clinique (Phase 2).
Valide toutes les règles du protocole, les calculs MAPA, le dipping, la variabilité,
la détection d'anomalies explicable et les indicateurs de dépistage à 4 cadrans.
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from analysis.config import (
    THRESHOLDS_ESH,
    THRESHOLDS_AHA,
    SAFETY_THRESHOLDS,
    LEGAL_NOTICE
)
from analysis.home_processor import (
    load_and_validate_home_data,
    process_home_measurements
)
from analysis.mapa_processor import (
    load_and_validate_mapa_data,
    process_mapa_measurements,
    classify_dipping
)
from analysis.variability import (
    compute_variability
)
from analysis.comparison import (
    compare_home_vs_mapa,
    compute_bland_altman
)
from analysis.anomaly_detector import (
    detect_anomalies,
    compute_quality_score
)
from analysis.screening import (
    classify_phenotype
)
from analysis.pipeline import (
    run_patient_analysis
)

# ==============================================================================
# FIXTURES DE DONNÉES SYNTHÉTIQUES
# ==============================================================================

@pytest.fixture
def sample_home_df():
    """Génère 3 jours de suivi à domicile avec 4 mesures par jour (2 AM, 2 PM)."""
    start_date = datetime(2026, 11, 1, 8, 0, 0)
    data = []
    # Jour 1 (sera exclu par le protocole)
    for period, hour in [("AM", 8), ("PM", 20)]:
        for m in range(2):
            data.append({
                "patient_id": "PAT_TEST",
                "timestamp": start_date + timedelta(hours=hour-8, minutes=m),
                "systolic": 150,
                "diastolic": 95,
                "pulse": 75,
                "period": period
            })
    # Jour 2 (inclus)
    for period, hour in [("AM", 8), ("PM", 20)]:
        for m in range(2):
            data.append({
                "patient_id": "PAT_TEST",
                "timestamp": start_date + timedelta(days=1, hours=hour-8, minutes=m),
                "systolic": 130 if period == "AM" else 126,
                "diastolic": 82 if period == "AM" else 80,
                "pulse": 70,
                "period": period
            })
    # Jour 3 (inclus)
    for period, hour in [("AM", 8), ("PM", 20)]:
        for m in range(2):
            data.append({
                "patient_id": "PAT_TEST",
                "timestamp": start_date + timedelta(days=2, hours=hour-8, minutes=m),
                "systolic": 132 if period == "AM" else 124,
                "diastolic": 84 if period == "AM" else 78,
                "pulse": 72,
                "period": period
            })
    return pd.DataFrame(data)

@pytest.fixture
def sample_mapa_df():
    """Génère 24h de MAPA (mesure toutes les 30 min, soit 48 mesures) avec dipping."""
    start_time = datetime(2026, 11, 2, 7, 0, 0)
    data = []
    for i in range(48):
        t = start_time + timedelta(minutes=30 * i)
        hour = t.hour
        is_night = (hour >= 22 or hour < 7)
        # Baisse nocturne de ~15%
        sys = 115 if is_night else 135
        dia = 70 if is_night else 85
        data.append({
            "patient_id": "PAT_TEST",
            "timestamp": t,
            "systolic": sys,
            "diastolic": dia,
            "pulse": 65 if is_night else 72
        })
    return pd.DataFrame(data)

# ==============================================================================
# TESTS AUTOMATISÉS DU PROTOCOLE À DOMICILE
# ==============================================================================

def test_home_day1_exclusion(sample_home_df):
    """Test 1: Vérifie que le Jour 1 est automatiquement exclu du calcul."""
    res = process_home_measurements(sample_home_df)
    assert res.total_raw_readings == 12
    assert res.day1_excluded_readings == 4
    assert res.valid_readings_count == 8
    # Vérifie que la date du jour 1 est bien la date minimale
    assert str(res.day1_date) == "2026-11-01"

def test_home_averages_calculation(sample_home_df):
    """Test 2: Vérifie l'exactitude des moyennes globales, AM et PM post-jour-1."""
    res = process_home_measurements(sample_home_df)
    # Jours 2 et 3 :
    # AM systoliques : 130, 130, 132, 132 -> moyenne = 131.0
    # PM systoliques : 126, 126, 124, 124 -> moyenne = 125.0
    # Global : (131*4 + 125*4) / 8 = 128.0
    assert pytest.approx(res.mean_systolic_am, 0.1) == 131.0
    assert pytest.approx(res.mean_systolic_pm, 0.1) == 125.0
    assert pytest.approx(res.mean_systolic_global, 0.1) == 128.0

# ==============================================================================
# TESTS DE L'ANALYSE MAPA ET DIPPING
# ==============================================================================

def test_mapa_day_night_segmentation(sample_mapa_df):
    """Test 3: Vérifie le découpage horaire Jour (07h-22h) et Nuit (22h-07h)."""
    res = process_mapa_measurements(sample_mapa_df)
    assert res.total_readings == 48
    # 07h00 à 22h00 = 15 heures -> 30 mesures de 30 min
    assert res.day_readings_count == 30
    # 22h00 à 07h00 = 9 heures -> 18 mesures
    assert res.night_readings_count == 18
    assert res.mean_systolic_day == 135.0
    assert res.mean_systolic_night == 115.0

def test_mapa_dipping_normal_classification(sample_mapa_df):
    """Test 4: Vérifie le calcul du dipping normal (entre 10% et 20%)."""
    res = process_mapa_measurements(sample_mapa_df)
    # (135 - 115) / 135 * 100 = 14.81%
    assert 10.0 <= res.dipping.dipping_percentage_sys <= 20.0
    assert res.dipping.category_key == "normal_dipper"

def test_dipping_categories_all():
    """Test 5: Vérifie la classification des 4 profils de dipping."""
    assert classify_dipping(25.0).category_key == "extreme_dipper"
    assert classify_dipping(15.0).category_key == "normal_dipper"
    assert classify_dipping(6.0).category_key == "non_dipper"
    assert classify_dipping(-5.0).category_key == "reverse_dipper"

# ==============================================================================
# TESTS DE LA VARIABILITÉ ET DU PIC MATINAL
# ==============================================================================

def test_variability_indicators(sample_home_df, sample_mapa_df):
    """Test 6: Vérifie le calcul de l'écart-type et du CV%."""
    home_res = process_home_measurements(sample_home_df)
    var = compute_variability(home_res.filtered_df, sample_mapa_df)
    assert var.home_sd_systolic > 0
    assert var.home_cv_systolic > 0
    assert var.mapa_24h_sd_sys is not None

def test_morning_surge_detection():
    """Test 7: Vérifie la détection d'un pic matinal excessif (>50 mmHg)."""
    # Création d'une MAPA avec un nadir très bas la nuit et une poussée matinale forte
    start = datetime(2026, 11, 2, 0, 0, 0)
    data = []
    for h in range(24):
        sys = 175 if (6 <= h <= 8) else (100 if (1 <= h <= 4) else 130)
        data.append({
            "patient_id": "PAT_SURGE",
            "timestamp": start + timedelta(hours=h),
            "systolic": sys,
            "diastolic": 75,
            "pulse": 70
        })
    df_mapa = load_and_validate_mapa_data(data)
    # DataFrame domicile fictif
    df_home = pd.DataFrame([
        {"timestamp": datetime(2026, 11, 3, 8, 0), "systolic": 130, "diastolic": 80, "period": "AM"},
        {"timestamp": datetime(2026, 11, 3, 20, 0), "systolic": 128, "diastolic": 78, "period": "PM"},
    ])
    var = compute_variability(df_home, df_mapa)
    assert var.morning_surge is not None
    # 175 - 100 = 75 mmHg > 50 mmHg
    assert var.morning_surge.surge_value_mmHg > 50
    assert var.morning_surge.is_excessive is True

# ==============================================================================
# TESTS DE DÉTECTION D'ANOMALIES ET SCORE DE QUALITÉ
# ==============================================================================

def test_anomalies_hypertensive_crisis():
    """Test 8: Vérifie le repérage d'une crise hypertensive (≥ 180/120 mmHg)."""
    data = [
        {"timestamp": datetime(2026, 11, 2, 8, 0), "systolic": 185, "diastolic": 90, "pulse": 80},
        {"timestamp": datetime(2026, 11, 2, 8, 1), "systolic": 130, "diastolic": 125, "pulse": 85},
    ]
    df = pd.DataFrame(data)
    anomalies = detect_anomalies(df)
    types = [a.anomaly_type for a in anomalies]
    assert "CRISE_HYPERTENSIVE" in types

def test_anomalies_sudden_jump():
    """Test 9: Vérifie la détection d'un écart brutal de tension en 1 minute."""
    data = [
        {"timestamp": datetime(2026, 11, 2, 8, 0), "systolic": 120, "diastolic": 80, "pulse": 70},
        {"timestamp": datetime(2026, 11, 2, 8, 1), "systolic": 155, "diastolic": 80, "pulse": 75}, # Saut de +35 mmHg
    ]
    df = pd.DataFrame(data)
    anomalies = detect_anomalies(df)
    types = [a.anomaly_type for a in anomalies]
    assert "SAUT_BRUTAL" in types

def test_quality_score_calculation(sample_home_df):
    """Test 10: Vérifie le calcul du score de qualité des données sur 100 points."""
    q_score = compute_quality_score(sample_home_df, expected_days=3)
    assert 0 <= q_score.overall_score <= 100
    assert q_score.adherence_grade in ["Excellente", "Bonne", "Moyenne", "Insuffisante"]

# ==============================================================================
# TESTS DE L'INDICATEUR DE DÉPISTAGE (4 CADRANS) ET MENTIONS LÉGALES
# ==============================================================================

def test_screening_four_phenotypes():
    """Test 11: Vérifie la classification dans les 4 cadrans selon l'ESH."""
    # 1. Normotendu (Domicile < 135/85, MAPA < 135/85)
    r1 = classify_phenotype(122, 78, 124, 79, reference_type="MAPA_JOUR", guideline="ESH")
    assert r1.phenotype_code == "NORMOTENSION"

    # 2. Effet Blouse Blanche (Domicile < 135/85, MAPA >= 135/85)
    r2 = classify_phenotype(120, 75, 145, 92, reference_type="MAPA_JOUR", guideline="ESH")
    assert r2.phenotype_code == "BLOUSE_BLANCHE"

    # 3. Hypertension Masquée (Domicile >= 135/85, MAPA < 135/85)
    r3 = classify_phenotype(142, 90, 125, 78, reference_type="MAPA_JOUR", guideline="ESH")
    assert r3.phenotype_code == "HYPERTENSION_MASQUEE"

    # 4. Hypertension Soutenue (Domicile >= 135/85, MAPA >= 135/85)
    r4 = classify_phenotype(145, 92, 148, 95, reference_type="MAPA_JOUR", guideline="ESH")
    assert r4.phenotype_code == "HYPERTENSION_SOUTENUE"

def test_mandatory_wording_and_disclaimer():
    """Test 12: Vérifie la présence des formulations obligatoires et l'absence du mot 'diagnostic'."""
    res = classify_phenotype(120, 80, 120, 80)
    assert "indicateur de dépistage" in res.indicator_title.lower()
    assert "discuter avec votre médecin" in res.mandatory_advice.lower()
    assert "diagnostic" not in res.phenotype_label.lower()
    assert len(res.legal_disclaimer) > 20

# ==============================================================================
# TEST DU PIPELINE GLOBAL DE BOUT EN BOUT
# ==============================================================================

def test_full_pipeline_orchestration(sample_home_df, sample_mapa_df):
    """Test 13: Vérifie l'exécution complète du pipeline et la sérialisation to_dict()."""
    report = run_patient_analysis(
        home_data=sample_home_df,
        mapa_data=sample_mapa_df,
        guideline="ESH"
    )
    assert report.patient_id == "PAT_TEST"
    assert report.home.mean_systolic_global > 0
    assert report.mapa is not None
    assert report.mapa.mean_systolic_24h > 0
    assert report.comparison is not None
    assert report.quality_score.overall_score > 0
    assert report.screening.phenotype_code in ["NORMOTENSION", "BLOUSE_BLANCHE", "HYPERTENSION_MASQUEE", "HYPERTENSION_SOUTENUE"]

    data_dict = report.to_dict()
    assert isinstance(data_dict, dict)
    assert "home" in data_dict
    assert "mapa" in data_dict
    assert "screening" in data_dict
