"""
Unit tests for SmartPulse UI components, data service, and PDF generation.
"""

try:
    import pytest
except ImportError:
    pytest = None
import pandas as pd
from datetime import datetime, date, time
from components.theme import get_bp_classification
from components.data_service import (
    create_initial_patient_dataset,
    add_single_home_reading,
    execute_clinical_analysis,
    generate_anonymized_research_export
)
from components.pdf_report import generate_clinician_pdf_bytes

def test_bp_classification_thresholds():
    """Validates classification boundaries under ESH guidelines in French."""
    assert get_bp_classification(118, 76, "ESH")["label"] == "Optimale"
    assert get_bp_classification(125, 82, "ESH")["label"] == "Normale"
    assert get_bp_classification(132, 84, "ESH")["label"] == "Normale Haute"
    assert get_bp_classification(145, 92, "ESH")["label"] == "Hypertension Grade 1"
    assert get_bp_classification(165, 105, "ESH")["label"] == "Hypertension Grade 2+"
    assert get_bp_classification(185, 122, "ESH")["label"] == "Urgence / Crise"

def test_initial_dataset_generation():
    """Checks that synthetic dataset creates expected 7-day protocol structure."""
    df_home, df_mapa = create_initial_patient_dataset("normal", days=7)
    assert len(df_home) == 28
    assert len(df_mapa) == 48
    assert "systolic" in df_home.columns
    assert "diastolic" in df_home.columns
    assert "period" in df_home.columns

def test_add_single_reading():
    """Tests appending a single manual home reading."""
    df_home, _ = create_initial_patient_dataset("normal", days=7)
    initial_count = len(df_home)
    updated_df = add_single_home_reading(
        df_home=df_home,
        patient_id="PAT_TEST",
        timestamp=datetime.now(),
        systolic=124,
        diastolic=82,
        pulse=70,
        period="AM",
        session_id="PAT_TEST_S15",
        context_flags="5min_rest_ok, coffee"
    )
    assert len(updated_df) == initial_count + 1
    last_row = updated_df.iloc[-1]
    assert last_row["systolic"] == 124
    assert last_row["diastolic"] == 82
    assert "coffee" in last_row["context_flags"]

def test_anonymized_research_export():
    """Checks that patient ID is hashed and relative days are computed."""
    df_home, _ = create_initial_patient_dataset("normal", days=7)
    anon_df = generate_anonymized_research_export(df_home)
    assert "consentement_recherche" in anon_df.columns
    assert bool(anon_df["consentement_recherche"].iloc[0]) is True
    assert anon_df["patient_id"].iloc[0].startswith("RECH_")
    assert "jour_relatif" in anon_df.columns

def test_pdf_generation_validity():
    """Validates that ReportLab produces valid non-empty PDF bytes."""
    df_home, df_mapa = create_initial_patient_dataset("normal", days=7)
    report = execute_clinical_analysis(df_home, df_mapa)
    pdf_bytes = generate_clinician_pdf_bytes(report.to_dict(), "PAT_TEST")
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 1000
    assert pdf_bytes.startswith(b"%PDF")
