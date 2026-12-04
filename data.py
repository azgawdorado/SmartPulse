import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_home_measurements(patient_id, profile_type, days=7):
    """
    Génère les mesures à domicile sur un nombre de jours personnalisable 
    (2 sessions par jour : AM et PM, 2 mesures par session espacées d'environ 1 minute).
    """
    data = []
    # On fixe la date de début en reculant du nombre de jours choisis
    start_date = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0) - timedelta(days=days)
    
    # Définition des niveaux de base selon le profil clinique
    if profile_type == "normal":
        base_sys, base_dia = 120, 78
    elif profile_type == "hypertendu":
        base_sys, base_dia = 145, 92
    elif profile_type == "blouse_blanche":
        base_sys, base_dia = 118, 76  # Normal à la maison
    elif profile_type == "masquee":
        base_sys, base_dia = 140, 90  # Élevé à la maison
    else:
        base_sys, base_dia = 120, 80

    session_counter = 1
    for day in range(days):
        current_day = start_date + timedelta(days=day)
        
        # Pour chaque jour : une session AM et une session PM
        for period in ["AM", "PM"]:
            session_hour = 8 if period == "AM" else 20
            session_time = current_day.replace(hour=session_hour)
            
            # 2 mesures par session (espacées d'environ 1 minute)
            for m in range(2):
                meas_time = session_time + timedelta(minutes=m)
                
                # Ajout de bruit aléatoire et d'arrondis (multiples de 5 pour simuler le tensiomètre)
                sys = int(round((base_sys + np.random.normal(0, 5)) / 5.0) * 5)
                dia = int(round((base_dia + np.random.normal(0, 4)) / 5.0) * 5)
                pulse = int(np.random.normal(70, 8))
                
                data.append({
                    "patient_id": patient_id,
                    "timestamp": meas_time,
                    "systolic": sys,
                    "diastolic": dia,
                    "pulse": pulse,
                    "session_id": f"{patient_id}_S{session_counter}",
                    "period": period,
                    "context_flags": "repos_ok" # Vérification des conditions de mesure
                })
            session_counter += 1
            
    return pd.DataFrame(data)

def generate_mapa_data(patient_id, profile_type):
    """
    Génère une MAPA de 24h (une mesure toutes les 30 minutes avec baisse nocturne)[cite: 6].
    """
    data = []
    start_time = datetime.now().replace(hour=6, minute=0, second=0, microsecond=0) - timedelta(days=1)
    
    # Configuration des seuils MAPA selon le profil
    if profile_type in ["normal", "masquee"]:
        base_sys, base_dia = 122, 80  # Normal en cabinet / MAPA
    else:
        base_sys, base_dia = 148, 95  # Élevé en cabinet / MAPA (Hypertendu ou Blouse blanche)

    for i in range(48): # 48 mesures sur 24h (toutes les 30 min)[cite: 6]
        meas_time = start_time + timedelta(minutes=30 * i)
        hour = meas_time.hour
        
        # Baisse nocturne (entre 23h et 6h)[cite: 6]
        diurnal_dip = 0.9 if (hour >= 23 or hour < 6) else 1.0
        
        sys = int(round((base_sys * diurnal_dip + np.random.normal(0, 6)) / 5.0) * 5)
        dia = int(round((base_dia * diurnal_dip + np.random.normal(0, 5)) / 5.0) * 5)
        pulse = int(np.random.normal(68, 7))
        
        data.append({
            "patient_id": patient_id,
            "timestamp": meas_time,
            "systolic": sys,
            "diastolic": dia,
            "pulse": pulse
        })
        
    return pd.DataFrame(data)

# ==========================================
# EXEMPLE D'UTILISATION AVEC JOURS PERSONNALISÉS
# ==========================================
if __name__ == "__main__":
    # Vous pouvez modifier ce nombre de jours selon vos besoins (ex: 3, 5, 7 jours...)[cite: 1]
    nombre_de_jours_souhaite = 7 
    
    profiles = ["normal", "hypertendu", "blouse_blanche", "masquee"]
    all_home_data = []
    all_mapa_data = []

    for prof in profiles:
        p_id = f"PAT_{prof.upper()}"
        
        # Appel de la fonction avec le nombre de jours paramétrable
        df_home = generate_home_measurements(p_id, prof, days=nombre_de_jours_souhaite)
        df_mapa = generate_mapa_data(p_id, prof)
        
        all_home_data.append(df_home)
        all_mapa_data.append(df_mapa)

    df_final_home = pd.concat(all_home_data, ignore_index=True)
    df_final_mapa = pd.concat(all_mapa_data, ignore_index=True)

    print(f"--- GÉNÉRATION RÉUSSIE ({nombre_de_jours_souhaite} jours de suivi) ---")
    print(f"Données à domicile générées : {df_final_home.shape[0]} lignes")
    print(f"Données MAPA générées : {df_final_mapa.shape[0]} lignes")
    print("\nAperçu des premières lignes (Domicile) :")
    print(df_final_home.head(4))