"""
Module de thème et style pour SmartPulse
Palette chaleureuse dans les nuances d'orange (abricot, corail, terracotta foncé).
Barre latérale dans un orange plus soutenu et typographie agrandie pour un confort de lecture optimal.
"""

import streamlit as st
import base64
import os
import textwrap

# Palette officielle SmartPulse (Nuances d'orange)
ORANGE_DARK = "#BF360C"       # Terracotta profond pour la sidebar
ORANGE_BURNT = "#D84315"      # Orange brûlé chaud
ORANGE_PRIMARY = "#FF6B4A"    # Corail chaleureux
ORANGE_VIBRANT = "#FF7043"    # Orange coucher de soleil
ORANGE_PEACH = "#FF8A65"      # Pêche douce
ORANGE_AMBER = "#FFA726"      # Ambre doré
ORANGE_LIGHT = "#FFE0B2"      # Tangerine clair
ORANGE_PALE = "#FFF3E0"       # Crème d'orange
ORANGE_BG = "#FFF9F6"         # Fond doux de l'application
TEXT_DARK = "#2B2D42"         # Anthracite lisible
TEXT_MUTED = "#606470"        # Gris ardoise pour texte secondaire
CARD_BORDER = "#FFD3C2"       # Bordure douce orangée

def get_base64_image(image_path: str) -> str:
    """Encode une image locale en base64."""
    if os.path.exists(image_path):
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    return ""

def apply_smartpulse_theme(logo_path: str = "assets/bp_logo.png"):
    """Injecte les styles CSS : sidebar orange foncé, police agrandie, cartes aérées."""
    css = textwrap.dedent(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Outfit:wght@500;600;700;800;900&display=swap');

html, body, [class*="css"] {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: {TEXT_DARK};
    font-size: 15px;
}}

/* Fond principal de l'application */
.stApp {{
    background-color: {ORANGE_BG};
}}

/* Barre latérale (Sidebar) en pêche pastel doux (blush) */
section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #FED6CD 0%, #FEE8E2 50%, #FED6CD 100%) !important;
    border-right: 1.5px solid #F5BDB1 !important;
}}

section[data-testid="stSidebar"] * {{
    color: {TEXT_DARK} !important;
}}

/* Labels et titres de la sidebar */
section[data-testid="stSidebar"] h1, 
section[data-testid="stSidebar"] h2, 
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] h4,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {{
    color: {TEXT_DARK} !important;
    font-weight: 600 !important;
}}

/* Sélecteurs et boutons radio dans la sidebar */
section[data-testid="stSidebar"] div[data-testid="stRadio"] label {{
    background: #FFFFFF !important;
    border: 1.2px solid #F5BDB1 !important;
    border-radius: 12px !important;
    padding: 8px 14px !important;
    margin-bottom: 6px !important;
    transition: all 0.2s ease !important;
    color: {TEXT_DARK} !important;
    box-shadow: 0 2px 6px rgba(216, 67, 21, 0.04) !important;
}}

section[data-testid="stSidebar"] div[data-testid="stRadio"] label:hover {{
    background: #FFF5F2 !important;
    border-color: {ORANGE_BURNT} !important;
}}

/* Dropdowns dans la sidebar */
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
    background-color: #FFFFFF !important;
    border-radius: 12px !important;
    border: 1.5px solid #F5BDB1 !important;
}}

section[data-testid="stSidebar"] div[data-baseweb="select"] * {{
    color: {TEXT_DARK} !important;
}}

/* Cartes et conteneurs agrandis et confortables */
.stContainer, [data-testid="stVerticalBlockBorderWrapper"] {{
    border-radius: 18px !important;
    border-color: {CARD_BORDER} !important;
    background-color: #FFFFFF !important;
    box-shadow: 0 4px 16px rgba(216, 67, 21, 0.05) !important;
    padding: 16px !important;
}}

/* Typographie augmentée pour les textes et titres */
h1 {{ font-size: 28px !important; font-weight: 800 !important; color: {ORANGE_BURNT} !important; }}
h2 {{ font-size: 22px !important; font-weight: 800 !important; color: {ORANGE_BURNT} !important; }}
h3 {{ font-size: 18px !important; font-weight: 700 !important; color: {TEXT_DARK} !important; }}
p, span, div {{ font-size: 14.5px; line-height: 1.55; }}

/* Boutons principaux */
.stButton > button {{
    border-radius: 14px !important;
    font-weight: 700 !important;
    font-size: 14.5px !important;
    padding: 8px 18px !important;
    transition: all 0.2s !important;
}}

/* Pastilles (st.pills) */
div[data-testid="stPills"] button {{
    border-radius: 16px !important;
    font-weight: 600 !important;
    font-size: 13.5px !important;
    padding: 6px 14px !important;
}}
</style>
""").strip()
    st.markdown(css, unsafe_allow_html=True)

def render_smartpulse_header(logo_path: str = "assets/bp_logo.png", title: str = "SmartPulse", subtitle: str = "Protocole de Tension Artérielle & Dépistage Clinique"):
    """Entête principal avec logo et statut du protocole."""
    logo_base64 = get_base64_image(logo_path)
    logo_img_tag = f'<img src="data:image/png;base64,{logo_base64}" style="width: 54px; height: 54px; border-radius: 16px; object-fit: cover; box-shadow: 0 4px 14px rgba(216, 67, 21, 0.25);">' if logo_base64 else '🫀'
    
    html = textwrap.dedent(f"""
<div style="display: flex; align-items: center; justify-content: space-between; padding: 4px 0 16px 0; border-bottom: 2px solid {CARD_BORDER}; margin-bottom: 20px;">
    <div style="display: flex; align-items: center; gap: 16px;">
        {logo_img_tag}
        <div>
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-family: 'Outfit', sans-serif; font-size: 26px; font-weight: 800; color: {ORANGE_BURNT};">{title}</span>
                <span style="background: {ORANGE_PALE}; color: {ORANGE_BURNT}; font-size: 12px; font-weight: 700; padding: 3px 10px; border-radius: 10px; border: 1px solid #FFD3C2;">RÉFÉRENTIEL ESH / AHA</span>
            </div>
            <div style="font-size: 13.5px; font-weight: 500; color: {TEXT_MUTED}; margin-top: 2px;">{subtitle}</div>
        </div>
    </div>
    <div style="text-align: right;">
        <div style="display: inline-flex; align-items: center; gap: 8px; background: #E8F5E9; padding: 5px 12px; border-radius: 12px; border: 1px solid #C8E6C9;">
            <span style="width: 9px; height: 9px; border-radius: 50%; background: #4CAF50; display: inline-block;"></span>
            <span style="font-size: 12px; font-weight: 700; color: #2E7D32;">Protocole Actif</span>
        </div>
        <div style="font-size: 11.5px; color: {TEXT_MUTED}; margin-top: 3px;">Exclusion Jour 1 Appliquée</div>
    </div>
</div>
""").strip()
    st.markdown(html, unsafe_allow_html=True)

def get_bp_classification(systolic: float, diastolic: float, guideline: str = "ESH") -> dict:
    """Classification officielle ESH / AHA en français."""
    if systolic >= 180 or diastolic >= 120:
        return {"label": "Urgence / Crise", "color": "#D32F2F", "bg": "#FFEBEE", "desc": "Avis Médical Immédiat Requis"}
    
    if guideline == "ESH":
        if systolic < 120 and diastolic < 80:
            return {"label": "Optimale", "color": "#2E7D32", "bg": "#E8F5E9", "desc": "Pression idéale au repos"}
        elif systolic < 130 and diastolic < 85:
            return {"label": "Normale", "color": "#388E3C", "bg": "#E8F5E9", "desc": "Pression équilibrée"}
        elif systolic < 135 and diastolic < 85:
            return {"label": "Normale Haute", "color": "#E65100", "bg": "#FFF3E0", "desc": "Proche du seuil domicile (135/85)"}
        elif systolic < 160 or diastolic < 100:
            return {"label": "Hypertension Grade 1", "color": "#D84315", "bg": "#FBE9E7", "desc": "Élévation modérée à surveiller"}
        else:
            return {"label": "Hypertension Grade 2+", "color": "#C2185B", "bg": "#FCE4EC", "desc": "Élévation soutenue"}
    else:  # AHA/ACC
        if systolic < 120 and diastolic < 80:
            return {"label": "Normale", "color": "#2E7D32", "bg": "#E8F5E9", "desc": "Tension cible"}
        elif systolic < 130 and diastolic < 80:
            return {"label": "Élevée", "color": "#E65100", "bg": "#FFF3E0", "desc": "Mesures hygiéno-diététiques conseillées"}
        elif systolic < 140 or diastolic < 90:
            return {"label": "HTA Stade 1", "color": "#D84315", "bg": "#FBE9E7", "desc": "Au-dessus de la cible domicile"}
        else:
            return {"label": "HTA Stade 2", "color": "#D32F2F", "bg": "#FFEBEE", "desc": "Évaluation clinique requise"}
