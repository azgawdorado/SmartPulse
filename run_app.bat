@echo off
setlocal enabledelayedexpansion
title SmartPulse - Suivi Tensionnel
echo ============================================================
echo   SmartPulse - Suivi Tensionnel et Depistage Clinique
echo   Protocole ESH / AHA - Interface Reactive
echo ============================================================
echo.

cd /d "%~dp0"

:: Set PYTHONPATH for internal modules
set "PYTHONPATH=%~dp0;%~dp0PRV\machine learning\pepsi;%~dp0PRV\machine learning\pepsi\bp tracker;%~dp0PRV\bp tracker data\bp tracker;%PYTHONPATH%"

set "PY_CMD="
set "SYS_PY="

:: 1. Check if an existing .venv is valid on this machine
if exist "%~dp0.venv\Scripts\python.exe" (
    "%~dp0.venv\Scripts\python.exe" -c "import sys" >nul 2>&1
    if !ERRORLEVEL! EQU 0 (
        set "PY_CMD=%~dp0.venv\Scripts\python.exe"
        goto :verify_deps
    ) else (
        echo [SmartPulse] Environnement virtuel perime detecte. Reinitialisation...
        rmdir /s /q "%~dp0.venv" >nul 2>&1
    )
)

:: 2. Find working system Python
py -3 -c "import sys" >nul 2>&1
if !ERRORLEVEL! EQU 0 (
    set "SYS_PY=py -3"
    goto :found_sys_py
)

py -c "import sys" >nul 2>&1
if !ERRORLEVEL! EQU 0 (
    set "SYS_PY=py"
    goto :found_sys_py
)

python -c "import sys" >nul 2>&1
if !ERRORLEVEL! EQU 0 (
    set "SYS_PY=python"
    goto :found_sys_py
)

:: Search standard install paths
for %%P in (
    "%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    "C:\Program Files\Python313\python.exe"
    "C:\Program Files\Python312\python.exe"
    "C:\Program Files\Python311\python.exe"
    "C:\Program Files\Python310\python.exe"
    "C:\Python313\python.exe"
    "C:\Python312\python.exe"
    "C:\Python311\python.exe"
    "C:\Python310\python.exe"
) do (
    if exist %%P (
        %%P -c "import sys" >nul 2>&1
        if !ERRORLEVEL! EQU 0 (
            set "SYS_PY=%%P"
            goto :found_sys_py
        )
    )
)

:: If no Python was found at all
echo ============================================================
echo   [ERREUR] Python introuvable sur votre ordinateur !
echo   [ERROR]  Python was not detected on your system.
echo ============================================================
echo.
echo   Pour utiliser SmartPulse, veuillez installer Python (3.10+) :
echo   1. Telechargez Python sur : https://www.python.org/downloads/
echo   2. Lors de l'installation, COCHEZ IMPERATIVEMENT :
echo      [x] "Add python.exe to PATH"
echo   3. Puis relancez simplement ce fichier (run_app.bat).
echo ============================================================
echo.
pause
exit /b 1

:found_sys_py
:: Check if system python already has the required packages
%SYS_PY% -c "import streamlit, plotly, reportlab" >nul 2>&1
if !ERRORLEVEL! EQU 0 (
    set "PY_CMD=%SYS_PY%"
    goto :launch
)

:: If dependencies are missing, auto-create a clean local .venv
echo [SmartPulse] Premier demarrage detecte.
echo [SmartPulse] Configuration automatique de l'environnement virtuel (.venv)...
%SYS_PY% -m venv "%~dp0.venv"
if !ERRORLEVEL! NEQ 0 (
    echo [SmartPulse] Impossible de creer .venv, installation directe...
    %SYS_PY% -m pip install -r "%~dp0requirements.txt"
    set "PY_CMD=%SYS_PY%"
    goto :launch
)

set "PY_CMD=%~dp0.venv\Scripts\python.exe"

:verify_deps
%PY_CMD% -c "import streamlit, plotly, reportlab" >nul 2>&1
if !ERRORLEVEL! NEQ 0 (
    echo [SmartPulse] Installation automatique des modules requis (streamlit, plotly, etc.)...
    echo [SmartPulse] Veuillez patienter quelques instants...
    %PY_CMD% -m pip install -r "%~dp0requirements.txt"
)

:launch
echo ============================================================
echo   Lancement de l'application SmartPulse...
echo   Ouverture automatique dans votre navigateur :
echo   http://localhost:8501
echo ============================================================
echo.

%PY_CMD% -m streamlit run "%~dp0app.py" --server.headless=false --browser.gatherUsageStats=false

if !ERRORLEVEL! NEQ 0 (
    echo.
    echo [SmartPulse] L'application s'est fermee avec une erreur.
    pause
)
