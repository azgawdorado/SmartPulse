# 🫀 SmartPulse - Blood Pressure Tracker & Clinical Protocol Assistant

An intuitive, research-grade **Blood Pressure Tracker** application, designed with a caring and friendly user experience. Built in warm **shades of orange** (peach, coral, terracotta, amber), incorporating the stylized heart logo, and powered by official clinical guidelines (ESH / AHA) and clinical screening.


## 📸 Visual Preview

![SmartPulse Dashboard](showcase/smartpulse_ui_showcase.jpg)

![SmartPulse Architecture](showcase/smartpulse_architecture.jpg)

---

## 🌟 Key Features

### 1. 🏠 Today (Home Dashboard)
- **Central Blood Pressure Status Circle:** A dynamic circular gauge displaying current systolic & diastolic readings, Mean Arterial Pressure (MAP), Heart Rate (BPM), and clinical classification.
- **Interactive Week Calendar:** Weekly pill bar with status indicators for completed measurements.
- **Guided Protocol Timers:**
  - 🧘 **5-Minute Pre-Rest Timer:** Breathing and relaxation guide (4s inhale, 4s hold, 6s exhale) to ensure resting conditions.
  - ⏳ **1-Minute Interval Timer:** Interval between consecutive readings during the same session.
  - **Clinical Pre-Flight Checklist:** Back supported, feet flat, arm at heart level, no caffeine/exercise 30 min prior.
- **Daily Symptom & Factor Buttons:**
  - Organized into intuitive categories: *Physical Sensations & Symptoms*, *Diet & Lifestyle Factors*, *Measurement Arm & Position*.
  - Fast pill-button toggling with live visual states.

### 2. 📝 Measurement Log & Interactive Records Table
- **Fast Entry Form:** Direct input of Date, Time, AM/PM Period, Session, Systolic & Diastolic sliders, Pulse, and custom flags.
- **Comprehensive Records Table:**
  - Color-coded category tags (Optimal, Normal, High-Normal, Grade 1, Grade 2, Hypertensive Crisis).
  - Automatic identification of **Day 1 (Excluded from clinical averages)** according to the ESH 7-day protocol.
  - Search, filter by period (AM/PM), filter by protocol validity.
- **One-Click Demo Profiles:** Instantly load calibrated clinical synthetic profiles:
  - 🟢 **Normotensive Profile**
  - 🔴 **Sustained Hypertension**
  - 🟡 **White-Coat Effect**
  - 🟠 **Masked Hypertension**
- **Data Export & Privacy:**
  - Standard CSV Export.
  - **Anonymized Research-Grade CSV Export** with pseudo-hashed IDs and consent flag.
- **24-Hour Ambulatory Blood Pressure Monitoring (MAPA / ABPM) Import:** Upload MAPA CSV (48 readings over 24h).

### 3. 📊 Blood Pressure History & Clinical Trends
- **7-Day Longitudinal Trend Curve:** Interactive Plotly chart with systolic/diastolic curves, target normal bands (<135/85 mmHg), AM/PM markers, and Day 1 exclusion demarcation.
- **Morning (AM) vs Evening (PM) Bar Comparison:** Evaluates diurnal variations and morning surge.
- **Statistical Spread & Boxplots:** Distribution of systolic and diastolic readings with outlier whiskers.
- **24-Hour MAPA Circadian Curve:** 48-reading timeline illustrating day (07h-22h) and night (22h-07h) intervals.

### 4. 🧠 Machine Learning Insights & Clinical Recommendations
- **4-Quadrant Clinical Phenotype Matrix:**
  - Cross-references home validated averages with reference values (office visit or daytime MAPA).
  - 2D interactive scatter plot classifying patients into:
    - **Normotensive Profile** (Normal everywhere)
    - **White-Coat Effect** (High in clinic, normal at home)
    - **Masked Hypertension** (Normal in clinic, persistently high at home)
    - **Sustained Hypertension** (Elevated everywhere)
- **Data Quality Scorecard (/100):**
  - Evaluates Completeness (/40), Spacing (/25), Digit Preference / rounding (/15), and Physiological Plausibility (/20).
- **Anomaly Detection & Safety Radar:**
  - Hypertensive crisis detection (≥180/120 mmHg) with immediate medical alert.
  - Sudden jump detection (>25 mmHg shift in <10 min).
  - Pulse pressure flags (pinched <25 mmHg or widened >80 mmHg).
- **Nocturnal Dipping Profile & Circadian Risk:**
  - Evaluates systolic night drop percentage: Normal Dipper (10-20%), Non-Dipper (0-10%), Reverse Dipper (<0%), Extreme Dipper (>20%).
- **Personalized Lifestyle Advice Cards:**
  - 🥗 Sodium reduction (<2,000 mg/day) & DASH dietary pattern.
  - 🏃 Aerobic pacing (150 min/week).
  - 🧘 Autonomic relaxation & resonant slow breathing.
  - 🩺 Doctor discussion questions list.
- **Guidelines Switcher:** Dynamic toggle between **ESH (135/85)** and **AHA/ACC (130/80)** standards.
- **Strict Compliance:** Strictly formatted as *"screening indicator"* and *"to discuss with your doctor"*, never *"diagnostic"*.

### 5. 📄 Clinician Report (1-Page PDF Export)
- Clean, professional 1-page PDF generated with **ReportLab**.
- Summarizes 7-day home averages (Day 1 excluded), MAPA comparison, quality score, variability (SD & CV%), and phenotype screening results.
- Ready to print or hand to a physician or cardiologist.

---

## 🚀 How to Run the Application (Zero Configuration)

Anyone receiving this project folder can run it without manual setup:

### Windows (1-Click)
Double-click `run_app.bat` in the project root.
- Automatically locates Python on the machine (`py`, `python`, or local paths).
- Automatically installs required dependencies into an isolated virtual environment (`.venv`) on first launch if missing.
- Automatically opens the application in your default web browser.

### macOS / Linux
Open a terminal in the project folder and run:
```bash
./run_app.sh
```

### Manual Command Line (PowerShell / Terminal)
```powershell
pip install -r requirements.txt
py -m streamlit run app.py
```
*(or `python -m streamlit run app.py`)*

The web dashboard is served at **http://localhost:8501**.

---

## 🧪 Running Automated Unit Tests
To run the automated unit tests:
```powershell
py -m pytest tests -v
```
All tests cover protocol rules, day 1 exclusion, dipping calculation, anomaly detection, screening classification, and PDF generation.

---

## ⚠️ Medical Disclaimer
SmartPulse is an educational and screening-support prototype aligned with ESH/AHA guidelines. All outputs are strictly **screening indicators** designed to support discussions with a physician—never a medical diagnosis or substitute for professional clinical care.
