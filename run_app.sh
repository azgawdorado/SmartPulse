#!/usr/bin/env bash
# ============================================================
# SmartPulse - macOS / Linux Launcher
# ============================================================

cd "$(dirname "$0")"

echo "============================================================"
echo "  SmartPulse - Suivi Tensionnel et Depistage Clinique"
echo "============================================================"
echo ""

# Find Python 3
if command -v python3 &>/dev/null; then
    SYS_PY=python3
elif command -v python &>/dev/null; then
    SYS_PY=python
else
    echo "============================================================"
    echo "  [ERREUR] Python 3 est introuvable !"
    echo "  Veuillez installer Python 3.10+ depuis https://www.python.org/"
    echo "============================================================"
    exit 1
fi

export PYTHONPATH="$(pwd):$(pwd)/PRV/machine learning/pepsi:$(pwd)/PRV/machine learning/pepsi/bp tracker:$(pwd)/PRV/bp tracker data/bp tracker:$PYTHONPATH"

# Check if .venv is valid
if [ -d ".venv" ] && [ -f ".venv/bin/python" ]; then
    if .venv/bin/python -c "import sys" &>/dev/null; then
        PY_CMD=".venv/bin/python"
    else
        echo "[SmartPulse] Resetting outdated .venv..."
        rm -rf .venv
    fi
fi

# Detect system packages or create .venv
if [ -z "$PY_CMD" ]; then
    if $SYS_PY -c "import streamlit, plotly, reportlab" &>/dev/null; then
        PY_CMD="$SYS_PY"
    else
        echo "[SmartPulse] Initial setup: creating virtual environment (.venv)..."
        $SYS_PY -m venv .venv
        .venv/bin/pip install --upgrade pip
        .venv/bin/pip install -r requirements.txt
        PY_CMD=".venv/bin/python"
    fi
fi

# Verify dependencies in PY_CMD
if ! $PY_CMD -c "import streamlit, plotly, reportlab" &>/dev/null; then
    echo "[SmartPulse] Installing required packages..."
    $PY_CMD -m pip install -r requirements.txt
fi

echo "============================================================"
echo "  Starting SmartPulse on http://localhost:8501..."
echo "============================================================"

$PY_CMD -m streamlit run app.py --server.headless=false --browser.gatherUsageStats=false
