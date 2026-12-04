import pandas as pd
import numpy as np

def apply_protocol_and_calculate_averages(df_home):
    """
    Applique le protocole médical sur les mesures à domicile :
    1. Exclusion automatique du Jour 1 (règle ESH / RACGP)
    2. Calcul des moyennes globales, du matin (AM) et du soir (PM)
    """
    if df_home.empty:
        return "Aucune donnée fournie."

    # Assurez-vous que la colonne timestamp est bien au format date/heure
    df_home['timestamp'] = pd.to_datetime(df_home['timestamp'])
    
    # 1. IDENTIFICATION ET EXCLUSION DU JOUR 1
    first_date = df_home['timestamp'].min().date()
    df_filtered = df_home[df_home['timestamp'].dt.date > first_date].copy()
    
    print(f"\n--- RÈGLE DU PROTOCOLE ---")
    print(f"Date du Jour 1 exclue des calculs : {first_date}")
    print(f"Nombre de mesures avant exclusion : {len(df_home)}")
    print(f"Nombre de mesures après exclusion du jour 1 : {len(df_filtered)}")
    
    # 2. CALCUL DES MOYENNES SUR LES JOURS RESTANTS
    results = {}
    
    # Moyenne globale à domicile
    results['mean_systolic_global'] = df_filtered['systolic'].mean()
    results['mean_diastolic_global'] = df_filtered['diastolic'].mean()
    
    # Moyenne du Matin (AM)
    df_am = df_filtered[df_filtered['period'] == 'AM']
    results['mean_systolic_am'] = df_am['systolic'].mean()
    results['mean_diastolic_am'] = df_am['diastolic'].mean()
    
    # Moyenne du Soir (PM)
    df_pm = df_filtered[df_filtered['period'] == 'PM']
    results['mean_systolic_pm'] = df_pm['systolic'].mean()
    results['mean_diastolic_pm'] = df_pm['diastolic'].mean()
    
    return results

def process_patient_measurements(raw_data):
    """
    FONCTION PASSERELLE (Point d'entrée de vos inputs) :
    Reçoit les données brutes du patient (provenant de l'interface ou d'un test),
    valide leur structure, puis déclenche le calcul du protocole.
    """
    # 1. Conversion des inputs en DataFrame Pandas si ce n'est pas déjà le cas
    if isinstance(raw_data, list):
        df = pd.DataFrame(raw_data)
    elif isinstance(raw_data, pd.DataFrame):
        df = raw_data.copy()
    else:
        raise TypeError("Les données d'entrée doivent être une liste de dictionnaires ou un DataFrame Pandas.")
    
    # 2. Validation des colonnes obligatoires (Sécurité des inputs)
    expected_columns = ['patient_id', 'timestamp', 'systolic', 'diastolic', 'session_id', 'period']
    for col in expected_columns:
        if col not in df.columns:
            raise ValueError(f"Erreur : La colonne obligatoire '{col}' est manquante dans les inputs du patient !")
            
    # 3. Transmission au moteur de calcul
    return apply_protocol_and_calculate_averages(df)

# ==========================================
# EXÉCUTION ET TEST LOCAL
# ==========================================
if __name__ == "__main__":
    # Importation du générateur de test pour simuler un patient
    from data import generate_home_measurements
    
    print("--- Simulation d'un patient hypertendu sur 7 jours ---")
    df_patient = generate_home_measurements("PAT_TEST", "hypertendu", days=7)
    
    # Appel de la fonction passerelle avec les inputs simulés
    moyennes = process_patient_measurements(df_patient)
    
    # Affichage des résultats finaux propres
    print("\n--- RÉSULTATS MÉDICAUX FINAUX (Jour 1 exclu) ---")
    print(f"Moyenne Globale : {moyennes['mean_systolic_global']:.1f} / {moyennes['mean_diastolic_global']:.1f} mmHg")
    print(f"Moyenne Matin (AM) : {moyennes['mean_systolic_am']:.1f} / {moyennes['mean_diastolic_am']:.1f} mmHg")
    print(f"Moyenne Soir (PM) : {moyennes['mean_systolic_pm']:.1f} / {moyennes['mean_diastolic_pm']:.1f} mmHg")