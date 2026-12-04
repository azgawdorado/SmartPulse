"""
SmartPulse - Application de Suivi Tensionnel & Dépistage Clinique
Palette chaleureuse et bienveillante dans les tons orange/terracotta.
Entièrement en français, disposition verticale aérée, navigation réorganisée.
"""

import streamlit as st
import pandas as pd
import os
import sys
import textwrap

# Configuration de la page
st.set_page_config(
    page_title="SmartPulse • Protocole de Tension Artérielle",
    page_icon="🫀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuration des chemins
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

for sub in [
    os.path.join(ROOT_DIR, "PRV", "machine learning", "pepsi"),
    os.path.join(ROOT_DIR, "machine learning", "pepsi"),
    os.path.join(ROOT_DIR, "PRV", "machine learning", "pepsi", "bp tracker"),
    os.path.join(ROOT_DIR, "machine learning", "pepsi", "bp tracker"),
    os.path.join(ROOT_DIR, "PRV", "bp tracker data", "bp tracker"),
    os.path.join(ROOT_DIR, "bp tracker data", "bp tracker"),
]:
    if os.path.exists(sub) and sub not in sys.path:
        sys.path.append(sub)

from components.theme import (
    apply_smartpulse_theme, render_smartpulse_header, get_base64_image,
    ORANGE_PRIMARY, ORANGE_BURNT, ORANGE_PEACH, ORANGE_PALE,
    TEXT_DARK, TEXT_MUTED, CARD_BORDER
)
from components.data_service import (
    create_initial_patient_dataset, execute_clinical_analysis,
    DEMO_PROFILES
)
from components.home_view import render_home_page
from components.log_view import render_log_page
from components.history_view import render_history_page
from components.insights_view import render_insights_page
from components.pdf_report import generate_clinician_pdf_bytes

# Initialisation de l'état de session
if "initialized" not in st.session_state:
    df_h, df_m = create_initial_patient_dataset("normal", days=7)
    st.session_state["df_home"] = df_h
    st.session_state["df_mapa"] = df_m
    st.session_state["patient_id"] = "PAT_NORMAL"
    st.session_state["current_profile"] = "normal"
    st.session_state["guideline"] = "ESH"
    st.session_state["nav_tab"] = "Accueil (Aujourd'hui)"
    st.session_state["user_tags"] = set(["5min_rest_ok", "relaxed", "meds_taken"])
    st.session_state["initialized"] = True

# Application du thème CSS
LOGO_PATH = os.path.join(ROOT_DIR, "assets", "bp_logo.png")
apply_smartpulse_theme(LOGO_PATH)

# ========================================================
# BARRE LATÉRALE GAUCHE (SIDEBAR) - ORANGE PLUS FONCÉ
# Profil Actif EN PREMIER, puis Navigation EN DESSOUS
# ========================================================
with st.sidebar:
    # Logo officiel positionné en haut (vrai logo bp_logo.png)
    sidebar_logo_b64 = get_base64_image(LOGO_PATH)
    sidebar_logo_tag = f'<img src="data:image/png;base64,{sidebar_logo_b64}" style="width: 58px; height: 58px; border-radius: 16px; object-fit: cover; margin-bottom: 6px; box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);">' if sidebar_logo_b64 else '🫀'

    st.markdown(textwrap.dedent(f"""
    <div style="text-align: center; padding: 2px 0 10px 0;">
        {sidebar_logo_tag}
        <div style="font-family: 'Outfit', sans-serif; font-size: 22px; font-weight: 800; color: #D84315; letter-spacing: 0.5px;">
            SmartPulse
        </div>
        <div style="font-size: 11.5px; font-weight: 600; color: #8D5B4C;">
            Suivi Tensionnel & Dépistage
        </div>
    </div>
    """).strip(), unsafe_allow_html=True)

    st.markdown("<hr style='margin: 8px 0; border: none; border-top: 1px solid rgba(216, 67, 21, 0.15);'>", unsafe_allow_html=True)

    # 1. EN PREMIER : PROFIL DU PATIENT ACTIF
    st.markdown("#### 👤 Profil du Patient Actif")
    curr_profile = st.session_state.get("current_profile", "normal")
    prof_labels_fr = {
        "normal": "🟢 Normotendu (Normal)",
        "hypertendu": "🔴 Hypertension Soutenue",
        "blouse_blanche": "🟡 Effet Blouse Blanche",
        "masquee": "🟠 Hypertension Masquée"
    }
    prof_choice = st.selectbox(
        "Scénario Clinique :",
        options=list(DEMO_PROFILES.keys()),
        format_func=lambda k: prof_labels_fr.get(k, k),
        index=list(DEMO_PROFILES.keys()).index(curr_profile) if curr_profile in DEMO_PROFILES else 0
    )
    if prof_choice != curr_profile:
        h, m = create_initial_patient_dataset(prof_choice, days=7)
        st.session_state["df_home"] = h
        st.session_state["df_mapa"] = m
        st.session_state["patient_id"] = f"PAT_{prof_choice.upper()}"
        st.session_state["current_profile"] = prof_choice
        st.toast(f"Profil basculé : {prof_labels_fr.get(prof_choice)}", icon="🔄")
        st.rerun()

    # Référentiel médical ESH / AHA
    st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)
    st.markdown("#### ⚖️ Référentiel Médical")
    guideline_choice = st.radio(
        "Seuils Officiels :",
        options=["ESH (Société Européenne - 135/85)", "AHA (American Heart - 130/80)"],
        index=0 if st.session_state["guideline"] == "ESH" else 1,
        label_visibility="collapsed"
    )
    new_g = "ESH" if "ESH" in guideline_choice else "AHA"
    if new_g != st.session_state["guideline"]:
        st.session_state["guideline"] = new_g
        st.toast(f"Référentiel mis à jour : {new_g}", icon="⚖️")
        st.rerun()

    st.markdown("<hr style='margin: 12px 0; border: none; border-top: 1px solid rgba(216, 67, 21, 0.15);'>", unsafe_allow_html=True)

    # 2. EN DESSOUS : NAVIGATION PAGES
    st.markdown("#### 🧭 Navigation")
    nav_options = [
        "Accueil (Aujourd'hui)",
        "Tableau des Mesures",
        "Historique & Tendances",
        "Recommandations Cliniques",
        "Rapport Clinicien",
        "Protocole & Règles"
    ]
    default_idx = nav_options.index(st.session_state["nav_tab"]) if st.session_state["nav_tab"] in nav_options else 0
    selected_nav = st.radio(
        "Accéder à la page :",
        options=nav_options,
        index=default_idx,
        label_visibility="collapsed"
    )
    st.session_state["nav_tab"] = selected_nav

    st.markdown("<hr style='margin: 12px 0; border: none; border-top: 1px solid rgba(216, 67, 21, 0.15);'>", unsafe_allow_html=True)

    # Rappel du protocole
    st.markdown(textwrap.dedent(f"""
    <div style="background: rgba(255, 255, 255, 0.85); border: 1.2px solid #F5BDB1; border-radius: 12px; padding: 12px; font-size: 12px; color: {TEXT_DARK}; box-shadow: 0 2px 8px rgba(216, 67, 21, 0.05);">
        <b style="color: #D84315;">📋 RÈGLE DES 7 JOURS :</b><br/>
        • 2 mesures Matin & 2 mesures Soir<br/>
        • <b>Jour 1 exclu d'office</b><br/>
        • Seuil domicile : <b>135 / 85 mmHg</b>
    </div>
    """).strip(), unsafe_allow_html=True)

# ========================================================
# ZONE PRINCIPALE DE L'APPLICATION
# ========================================================
render_smartpulse_header(logo_path=LOGO_PATH)

# PAGE 1 : ACCUEIL
if st.session_state["nav_tab"] == "Accueil (Aujourd'hui)":
    render_home_page()

# PAGE 2 : TABLEAU DES MESURES
elif st.session_state["nav_tab"] == "Tableau des Mesures":
    render_log_page()

# PAGE 3 : HISTORIQUE & TENDANCES
elif st.session_state["nav_tab"] == "Historique & Tendances":
    render_history_page()

# PAGE 4 : RECOMMANDATIONS CLINIQUES (sans terme de ML ni AI, disposition verticale)
elif st.session_state["nav_tab"] == "Recommandations Cliniques":
    render_insights_page()

# PAGE 5 : RAPPORT CLINICIEN (Disposition entièrement verticale)
elif st.session_state["nav_tab"] == "Rapport Clinicien":
    st.markdown(textwrap.dedent(f"""
    <div style="margin-bottom: 18px;">
        <span style="font-family: 'Outfit', sans-serif; font-size: 24px; font-weight: 800; color: {TEXT_DARK};">
            Rapport Clinicien de Synthèse (PDF 1 Page)
        </span>
        <div style="font-size: 13.5px; color: {TEXT_MUTED}; margin-top: 3px;">
            Document officiel standardisé d'une seule page prêt pour consultation médicale ou archivage au dossier patient.
        </div>
    </div>
    """).strip(), unsafe_allow_html=True)

    df_h = st.session_state.get("df_home", pd.DataFrame())
    df_m = st.session_state.get("df_mapa", pd.DataFrame())
    pid = st.session_state.get("patient_id", "PAT_NORMAL")
    guide = st.session_state.get("guideline", "ESH")

    if df_h.empty:
        st.warning("Aucune mesure disponible pour générer le rapport clinicien.")
    else:
        rep = execute_clinical_analysis(df_h, df_m if not df_m.empty else None, guideline=guide)
        if rep:
            pdf_bytes = generate_clinician_pdf_bytes(rep.to_dict(), patient_id=pid, logo_path=LOGO_PATH)
            
            # Organisation verticale séquentielle
            with st.container(border=True):
                st.markdown(textwrap.dedent(f"""
                <div style="font-weight: 800; font-size: 17px; color: {ORANGE_BURNT}; margin-bottom: 10px;">
                    📄 Contenu Médical du Rapport PDF
                </div>
                <div style="font-size: 14.5px; color: {TEXT_DARK}; line-height: 1.6;">
                    Ce document synthétique d'une seule page regroupe :
                    <ul style="margin-top: 6px;">
                        <li><b>Moyennes validées du protocole :</b> Globale ({rep.home.mean_systolic_global:.0f}/{rep.home.mean_diastolic_global:.0f} mmHg), Matin AM ({rep.home.mean_systolic_am:.0f}/{rep.home.mean_diastolic_am:.0f}), Soir PM ({rep.home.mean_systolic_pm:.0f}/{rep.home.mean_diastolic_pm:.0f})</li>
                        <li><b>Exclusion du Jour 1 :</b> {rep.home.day1_excluded_readings} mesures initiales automatiquement écartées</li>
                        <li><b>Score de qualité des données :</b> {rep.quality_score.overall_score}/100 (Adhérence {rep.quality_score.adherence_grade})</li>
                        <li><b>Profil MAPA 24h & Rythme Nycthéméral :</b> {rep.mapa.dipping.category_label if rep.mapa else 'Non renseigné'} ({rep.mapa.dipping.dipping_percentage_sys:+.1f}% de baisse nocturne si disponible)</li>
                        <li><b>Indicateur de dépistage :</b> {rep.screening.phenotype_label}</li>
                        <li><b>Mentions déontologiques légales obligatoires</b></li>
                    </ul>
                </div>
                """).strip(), unsafe_allow_html=True)

                st.download_button(
                    label="📥 Télécharger le Rapport Clinicien en PDF (1 Page)",
                    data=pdf_bytes,
                    file_name=f"SmartPulse_Rapport_Clinicien_{pid}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

            st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

            with st.container(border=True):
                st.markdown(textwrap.dedent(f"""
                <div style="font-weight: 800; font-size: 16px; color: {ORANGE_BURNT}; margin-bottom: 8px;">
                    💡 Conseils pour votre Consultation Médicale
                </div>
                <div style="font-size: 14px; color: {TEXT_DARK}; line-height: 1.6;">
                    Présentez ce rapport à votre médecin traitant ou cardiologue. Ce document permet de distinguer une véritable hypertension soutenue d'une réaction d'alerte en cabinet médical (effet blouse blanche), et met en évidence d'éventuelles anomalies du rythme nocturne invisibles lors d'une consultation ponctuelle.
                </div>
                """).strip(), unsafe_allow_html=True)

# PAGE 6 : PROTOCOLE & RÈGLES (Typographie agrandie, organisation verticale)
elif st.session_state["nav_tab"] == "Protocole & Règles":
    st.markdown(textwrap.dedent(f"""
    <div style="margin-bottom: 18px;">
        <span style="font-family: 'Outfit', sans-serif; font-size: 24px; font-weight: 800; color: {TEXT_DARK};">
            Protocole Médical Officiel & Déontologie
        </span>
        <div style="font-size: 14px; color: {TEXT_MUTED}; margin-top: 3px;">
            Règles officielles de la Société Européenne d'Hypertension (ESH) et de l'American Heart Association (AHA).
        </div>
    </div>
    """).strip(), unsafe_allow_html=True)

    # 1. Protocole des 7 jours (Police agrandie, pleine largeur)
    with st.container(border=True):
        st.markdown(textwrap.dedent(f"""
        <div style="font-weight: 800; font-size: 18px; color: {ORANGE_BURNT}; margin-bottom: 10px;">
            📜 Protocole d'Automesure Tensionnelle à Domicile (Règle des 7 Jours)
        </div>
        <div style="font-size: 15px; color: {TEXT_DARK}; line-height: 1.65;">
            <ul>
                <li><b>Durée :</b> 7 jours consécutifs de suivi régulier.</li>
                <li><b>Sessions journalières :</b> 2 sessions par jour (1 le matin au lever avant le petit-déjeuner, 1 le soir avant le coucher ou le dîner).</li>
                <li><b>Prises par session :</b> 2 mesures consécutives espacées d'environ 1 minute de repos, en conservant le brassard au bras.</li>
                <li><b>Règle d'exclusion du Jour 1 :</b> Le premier jour complet (les 4 premières mesures) est automatiquement exclu du calcul des moyennes en raison du stress initial d'adaptation et de l'appréhension.</li>
                <li><b>Conditions préalables de repos :</b> 5 minutes de repos complet assis avant la première mesure, dos soutenu, pieds à plat, bras à hauteur du cœur, sans avoir bu de café ni fumé dans les 30 minutes précédentes.</li>
            </ul>
        </div>
        """).strip(), unsafe_allow_html=True)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 2. Les 4 phénotypes cliniques (Police agrandie, pleine largeur)
    with st.container(border=True):
        st.markdown(textwrap.dedent(f"""
        <div style="font-weight: 800; font-size: 18px; color: {ORANGE_BURNT}; margin-bottom: 10px;">
            🎯 Les 4 Phénotypes Cliniques de Dépistage
        </div>
        <div style="font-size: 15px; color: {TEXT_DARK}; line-height: 1.65;">
            En croisant les mesures prises au repos à domicile avec la mesure de référence (en cabinet médical ou MAPA diurne de jour) :
            <ul>
                <li><b>Profil Normotendu :</b> Valeurs normales à domicile (&lt; 135/85 mmHg) et en milieu médical (&lt; 140/90 mmHg).</li>
                <li><b>Effet Blouse Blanche :</b> Chiffres tensionnels élevés chez le médecin ou lors du port du brassard MAPA, mais se normalisant au repos à la maison. Suggère une réaction de stress.</li>
                <li><b>Hypertension Masquée :</b> Chiffres trompeusement normaux en cabinet, mais élevés lors des activités de la vie courante à domicile. Profil à sur-risque cardiovasculaire souvent sous-estimé.</li>
                <li><b>Hypertension Soutenue :</b> Pression artérielle durablement élevée dans tous les contextes de mesure.</li>
            </ul>
        </div>
        """).strip(), unsafe_allow_html=True)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 3. Seuils de sécurité et déontologie (Police agrandie, pleine largeur)
    with st.container(border=True):
        st.markdown(textwrap.dedent(f"""
        <div style="font-weight: 800; font-size: 18px; color: {ORANGE_BURNT}; margin-bottom: 10px;">
            ⚠️ Seuils d'Alerte Médicale & Formulations Imposées
        </div>
        <div style="font-size: 15px; color: {TEXT_DARK}; line-height: 1.65;">
            <ul>
                <li><b>Seuil de crise hypertensive :</b> Toute mesure atteignant ou dépassant <b>180 mmHg en systolique</b> ou <b>120 mmHg en diastolique</b> déclenche un message de sécurité immédiat.</li>
                <li><b>Hypotension sévère :</b> Systolique &lt; 90 mmHg ou Diastolique &lt; 60 mmHg.</li>
                <li><b>Formulations médico-légales imposées :</b> Les résultats sont obligatoirement présentés sous la mention <i>« indicateur de dépistage »</i> et <i>« à discuter avec votre médecin »</i>. L'application ne pose jamais de <i>« diagnostic »</i>.</li>
            </ul>
        </div>
        """).strip(), unsafe_allow_html=True)
