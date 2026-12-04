# Module d'Analyse Clinique (BP Tracker - Phase 2)

Ce module constitue le moteur d'analyse statistique et clinique du projet **BP Tracker**. Il est conçu pour traiter les mesures d'automesure tensionnelle à domicile (SBPM) et les enregistrements MAPA 24h (ABPM) conformément aux recommandations de la Société Européenne d'Hypertension (**ESH**) et de l'American Heart Association (**AHA/ACC**).

---

## 1. Fonctionnalités Clés

1. **Ingestion & Protocole d'Automesure** (`home_processor.py`) :
   - Validation de la structure des données et plausibilité physiologique.
   - Exclusion automatique du **Jour 1** (élimination du biais de stress initial).
   - Calcul des moyennes globales, diurnes (AM) et vespérales (PM), de la pression artérielle moyenne (PAM) et de la pression pulsée (PP).
   - Conservation du jeu de données filtré pour la variabilité et les tracés graphiques.

2. **Traitement MAPA 24h** (`mapa_processor.py`) :
   - Découpage circadien nycthéméral : **Jour** (07h00 - 22h00) et **Nuit** (22h00 - 07h00).
   - Calcul des moyennes 24h, jour et nuit.
   - Calcul du **Dipping nocturne** (% de baisse tensionnelle de nuit) et classification clinique :
     - *Extreme Dipper* (> 20%)
     - *Dipper normal* (10% à 20%)
     - *Non-Dipper* (0% à 10%)
     - *Reverse Dipper / Riser* (< 0%)

3. **Comparaison Domicile vs MAPA & Bland-Altman** (`comparison.py`) :
   - Calcul des écarts ($\Delta_{\text{systolique}}$, $\Delta_{\text{diastolique}}$).
   - Statistiques de concordance et limites d'agrément de **Bland-Altman** (biais moyen, intervalle à 95% $\pm 1.96 \cdot SD$).

4. **Variabilité & Pic Matinal** (`variability.py`) :
   - Écart-type ($SD$) et Coefficient de Variation ($CV\%$) à domicile et en MAPA.
   - Calcul du **Pic Matinal** (*Morning Blood Pressure Surge* - Sleep-trough surge) et détection des pics excessifs (> 50 mmHg).

5. **Détection d'Anomalies & Score de Qualité** (`anomaly_detector.py`) :
   - Repérage explicable des urgences hypertensives ($\ge 180/120$ mmHg), des hypotensions sévères, des sauts brutaux consécutifs ($\ge 25$ mmHg) et des pressions pulsées anormales.
   - Calcul du **Score de qualité des données sur 100 points** (complétude, espacement, arrondis, cohérence).

6. **Indicateur de Dépistage à 4 Cadrans** (`screening.py`) :
   - Matrice croisée Domicile / MAPA diurne :
     - *Normotension*
     - *Effet Blouse Blanche*
     - *Hypertension Masquée*
     - *Hypertension Soutenue*
   - Respect strict des exigences déontologiques : mentions obligatoires *« indicateur de dépistage »*, *« à discuter avec votre médecin »*, interdiction du terme *« diagnostic »*.

---

## 2. Guide d'Intégration pour la Phase 3 (Interface Streamlit & PDF)

Pour intégrer l'analyse dans Streamlit ou le générateur PDF, il suffit d'importer la façade unifiée `run_patient_analysis` :

```python
from analysis.pipeline import run_patient_analysis

# Exécution de l'analyse complète
report = run_patient_analysis(
    home_data="chemin/vers/mesures_domicile.csv",  # ou DataFrame / liste de dicts
    mapa_data="chemin/vers/mesures_mapa.csv",      # optionnel
    guideline="ESH"                                # 'ESH' ou 'AHA'
)

# Accès direct aux indicateurs clés :
print("Moyenne Domicile :", report.home.mean_systolic_global, "/", report.home.mean_diastolic_global)
print("Score de qualité :", report.quality_score.overall_score, "/100")
print("Phénotype :", report.screening.phenotype_label)
print("Dipping :", report.mapa.dipping.category_label)

# Données prêtes pour les graphiques Streamlit (Plotly / Matplotlib) :
df_courbe = report.home.filtered_df  # DataFrame complet post-jour-1
ba_points = report.comparison.bland_altman_systolic.points_data  # Points Bland-Altman

# Export complet au format dictionnaire (JSON-ready) :
payload = report.to_dict()
```

---

## 3. Lancer les Tests Automatisés

Le module inclut une suite de tests unitaires couvrant l'ensemble des règles métier sous `pytest` :

```powershell
pytest tests/ -v
```
