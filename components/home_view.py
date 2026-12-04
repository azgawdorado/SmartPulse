"""
Page d'Accueil SmartPulse (Aujourd'hui)
Disposition entièrement fluide, aérée et horizontale (sans découpage vertical gauche/droite).
Intègre :
- Barre de calendrier hebdomadaire
- Grand cercle central de tension (360° avec battement animé)
- Minuteur de repos dynamique et interactif (compte à rebours à la seconde)
- Les 3 blocs de symptômes et facteurs empilés verticalement l'un sous l'autre
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import textwrap
from .theme import (
    ORANGE_PRIMARY, ORANGE_BURNT, ORANGE_PEACH, ORANGE_AMBER,
    ORANGE_PALE, ORANGE_LIGHT, TEXT_DARK, TEXT_MUTED, CARD_BORDER,
    get_bp_classification
)
from .widgets import render_circle_widget, render_live_timer_widget

def render_week_calendar():
    """Barre de calendrier hebdomadaire réactive."""
    today = datetime.now()
    cols = st.columns(7)
    offsets = range(-3, 4)

    # Noms des jours en français
    jours_fr = {"Mon": "Lun", "Tue": "Mar", "Wed": "Mer", "Thu": "Jeu", "Fri": "Ven", "Sat": "Sam", "Sun": "Dim"}

    for idx, offset in enumerate(offsets):
        dt = today + timedelta(days=offset)
        day_en = dt.strftime("%a")
        day_name = jours_fr.get(day_en, day_en)
        day_num = dt.strftime("%d")
        is_today = (offset == 0)

        with cols[idx]:
            if is_today:
                st.markdown(textwrap.dedent(f"""
                <div style="background: linear-gradient(135deg, {ORANGE_PRIMARY} 0%, {ORANGE_BURNT} 100%); color: white; border-radius: 14px; padding: 10px 4px; text-align: center; box-shadow: 0 4px 12px rgba(216, 67, 21, 0.35);">
                    <div style="font-size: 11.5px; font-weight: 700; text-transform: uppercase;">{day_name}</div>
                    <div style="font-size: 19px; font-weight: 800; font-family: 'Outfit', sans-serif; margin-top: 1px;">{day_num}</div>
                    <div style="width: 6px; height: 6px; border-radius: 50%; background: white; margin: 3px auto 0 auto;"></div>
                </div>
                """).strip(), unsafe_allow_html=True)
            else:
                has_dot = offset < 0
                dot_style = f"background: {ORANGE_AMBER};" if has_dot else "background: transparent;"
                st.markdown(textwrap.dedent(f"""
                <div style="background: #FFFFFF; border: 1.5px solid {CARD_BORDER}; border-radius: 14px; padding: 10px 4px; text-align: center;">
                    <div style="font-size: 11.5px; font-weight: 600; color: {TEXT_MUTED}; text-transform: uppercase;">{day_name}</div>
                    <div style="font-size: 18px; font-weight: 700; color: {TEXT_DARK}; font-family: 'Outfit', sans-serif; margin-top: 1px;">{day_num}</div>
                    <div style="width: 5px; height: 5px; border-radius: 50%; {dot_style} margin: 3px auto 0 auto;"></div>
                </div>
                """).strip(), unsafe_allow_html=True)

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

def render_home_page():
    """Rendu de la page d'accueil : disposition entièrement séquentielle et horizontale."""
    # 1. Calendrier hebdomadaire en haut
    render_week_calendar()

    df_home = st.session_state.get("df_home", pd.DataFrame())
    guideline = st.session_state.get("guideline", "ESH")

    # Calcul des moyennes validées (exclusion Jour 1)
    latest_sys = 120.0
    latest_dia = 80.0
    latest_pulse = 70

    if not df_home.empty:
        if 'timestamp' in df_home.columns:
            df_home['timestamp'] = pd.to_datetime(df_home['timestamp'])
            first_date = df_home['timestamp'].min().date()
            df_filtered = df_home[df_home['timestamp'].dt.date > first_date]
            if df_filtered.empty:
                df_filtered = df_home
        else:
            df_filtered = df_home
        
        latest_sys = float(df_filtered['systolic'].mean())
        latest_dia = float(df_filtered['diastolic'].mean())
        latest_pulse = int(round(df_filtered['pulse'].mean())) if 'pulse' in df_filtered.columns else 70

    # 2. GRAND CERCLE DE SANTÉ (Pleine largeur, centré et aéré)
    with st.container(border=True):
        render_circle_widget(
            systolic=latest_sys,
            diastolic=latest_dia,
            pulse=latest_pulse,
            guideline=guideline,
            logo_path="assets/bp_logo.png",
            height=360
        )

        # Boutons d'action sous le cercle
        c_btn1, c_btn2 = st.columns(2)
        with c_btn1:
            if st.button("➕ Enregistrer une Mesure de Tension", use_container_width=True):
                st.session_state["nav_tab"] = "Tableau des Mesures"
                st.rerun()
        with c_btn2:
            if st.button("📋 Voir les Recommandations Cliniques", use_container_width=True):
                st.session_state["nav_tab"] = "Recommandations Cliniques"
                st.rerun()

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 3. MINUTEUR GUIDÉ DE REPOS & D'ESPACEMENT (Pleine largeur horizontale)
    with st.container(border=True):
        st.markdown(textwrap.dedent(f"""
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 26px;">⏱️</span>
                <div>
                    <div style="font-weight: 800; font-size: 16px; color: {TEXT_DARK};">Assistant de Mesure Guidée (Chronomètre Actif)</div>
                    <div style="font-size: 13px; color: {TEXT_MUTED};">5 minutes de repos avant la mesure • 1 minute d'intervalle entre les 2 prises</div>
                </div>
            </div>
            <span style="font-size: 11.5px; font-weight: 700; color: {ORANGE_BURNT}; background: {ORANGE_PALE}; padding: 4px 12px; border-radius: 10px;">
                RÈGLE OFFICIELLE ESH
            </span>
        </div>
        """).strip(), unsafe_allow_html=True)

        # Horloge interactive en temps réel - hauteur complète avec boîte orange fermée et finie
        render_live_timer_widget(height=245)

        # Checklist médicale parfaitement contenue à l'intérieur
        st.markdown(textwrap.dedent(f"""
        <div style="background: {ORANGE_PALE}; border-radius: 14px; padding: 10px 16px; margin: 4px 0 8px 0; border: 1.5px solid #FFD3C2; font-size: 12.5px; color: {TEXT_DARK}; display: flex; flex-wrap: wrap; gap: 12px; justify-content: space-between; align-items: center;">
            <span>✔️ <b>Position assise</b> dos soutenu, pieds à plat</span>
            <span>✔️ <b>Bras à hauteur du cœur</b> sur la table</span>
            <span>✔️ <b>Pas de café, tabac ni effort</b> 30 min avant</span>
            <span>✔️ <b>Environnement calme</b>, ne pas parler</span>
        </div>
        """).strip(), unsafe_allow_html=True)
        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 4. RÉSUMÉ DE LA SESSION DU JOUR (Matin AM vs Soir PM - Deux cartes indépendantes et élégantes)
    if not df_home.empty and 'period' in df_filtered.columns:
        df_am = df_filtered[df_filtered['period'] == 'AM']
        df_pm = df_filtered[df_filtered['period'] == 'PM']
        am_sys = int(round(df_am['systolic'].mean())) if not df_am.empty else int(round(latest_sys + 2))
        am_dia = int(round(df_am['diastolic'].mean())) if not df_am.empty else int(round(latest_dia + 1))
        am_pulse = int(round(df_am['pulse'].mean())) if not df_am.empty and 'pulse' in df_am.columns else 72

        pm_sys = int(round(df_pm['systolic'].mean())) if not df_pm.empty else int(round(latest_sys - 1))
        pm_dia = int(round(df_pm['diastolic'].mean())) if not df_pm.empty else int(round(latest_dia - 1))
        pm_pulse = int(round(df_pm['pulse'].mean())) if not df_pm.empty and 'pulse' in df_pm.columns else 68
    else:
        am_sys, am_dia, am_pulse = 122, 78, 72
        pm_sys, pm_dia, pm_pulse = 119, 76, 68

    am_cls = get_bp_classification(am_sys, am_dia, guideline)
    pm_cls = get_bp_classification(pm_sys, pm_dia, guideline)
    am_bg, am_col, am_lbl = am_cls["bg"], am_cls["color"], am_cls["label"]
    pm_bg, pm_col, pm_lbl = pm_cls["bg"], pm_cls["color"], pm_cls["label"]

    st.markdown(
        f'<div style="display: flex; justify-content: space-between; align-items: center; margin: 4px 0 10px 0;">'
        f'<span style="font-family: \'Outfit\', sans-serif; font-size: 18px; font-weight: 800; color: {TEXT_DARK};">📊 Bilan des Sessions Quotidiennes</span>'
        f'<span style="font-size: 11.5px; font-weight: 700; color: {ORANGE_BURNT}; background: {ORANGE_PALE}; padding: 4px 12px; border-radius: 10px; border: 1px solid #FFE0D3;">Protocole : 2 Mesures Matin • 2 Mesures Soir</span>'
        f'</div>',
        unsafe_allow_html=True
    )

    col_am, col_pm = st.columns(2)

    with col_am:
        html_am = (
            f'<div style="background: linear-gradient(135deg, #FFFFFF 0%, #FFF9F6 100%); '
            f'border: 1.5px solid {CARD_BORDER}; border-radius: 18px; padding: 18px 20px; '
            f'box-shadow: 0 4px 16px rgba(216, 67, 21, 0.05);">'
            f'<div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px;">'
            f'<div style="display: flex; align-items: center; gap: 10px;">'
            f'<div style="width: 38px; height: 38px; border-radius: 12px; background: {ORANGE_PALE}; display: flex; align-items: center; justify-content: center; font-size: 20px;">🌅</div>'
            f'<div><div style="font-weight: 800; font-size: 16px; color: {TEXT_DARK};">Session du Matin</div>'
            f'<div style="font-size: 12px; color: {TEXT_MUTED};">Au réveil • À jeun</div></div>'
            f'</div>'
            f'<span style="background: #E8F5E9; color: #2E7D32; font-size: 11px; font-weight: 800; padding: 4px 10px; border-radius: 20px; border: 1px solid #C8E6C9;">✓ 2/2 Prises</span>'
            f'</div>'
            f'<div style="display: flex; align-items: baseline; gap: 6px; margin: 10px 0 12px 0;">'
            f'<span style="font-family: \'Outfit\', sans-serif; font-size: 38px; font-weight: 900; color: {TEXT_DARK}; line-height: 1;">'
            f'{am_sys}<span style="color: {ORANGE_PEACH}; font-weight: 700; margin: 0 3px;">/</span>{am_dia}</span>'
            f'<span style="font-size: 12.5px; font-weight: 700; color: #8D99AE; text-transform: uppercase;">mmHg</span>'
            f'</div>'
            f'<div style="display: flex; align-items: center; justify-content: space-between; padding-top: 10px; border-top: 1px dashed #FFE0D3; font-size: 12px;">'
            f'<span style="color: {TEXT_MUTED}; font-weight: 600;">💓 <b>{am_pulse}</b> bpm</span>'
            f'<span style="background: {am_bg}; color: {am_col}; font-weight: 800; padding: 3px 10px; border-radius: 12px; font-size: 11.5px;">{am_lbl}</span>'
            f'<span style="color: {TEXT_MUTED}; font-weight: 600;">🕒 08:15</span>'
            f'</div>'
            f'</div>'
        )
        st.markdown(html_am, unsafe_allow_html=True)

    with col_pm:
        html_pm = (
            f'<div style="background: linear-gradient(135deg, #FFFFFF 0%, #FFF9F6 100%); '
            f'border: 1.5px solid {CARD_BORDER}; border-radius: 18px; padding: 18px 20px; '
            f'box-shadow: 0 4px 16px rgba(216, 67, 21, 0.05);">'
            f'<div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px;">'
            f'<div style="display: flex; align-items: center; gap: 10px;">'
            f'<div style="width: 38px; height: 38px; border-radius: 12px; background: {ORANGE_PALE}; display: flex; align-items: center; justify-content: center; font-size: 20px;">🌙</div>'
            f'<div><div style="font-weight: 800; font-size: 16px; color: {TEXT_DARK};">Session du Soir</div>'
            f'<div style="font-size: 12px; color: {TEXT_MUTED};">Avant dîner ou coucher</div></div>'
            f'</div>'
            f'<span style="background: #FFF3E0; color: {ORANGE_BURNT}; font-size: 11px; font-weight: 800; padding: 4px 10px; border-radius: 20px; border: 1px solid #FFE0B2;">✓ 2/2 Prises</span>'
            f'</div>'
            f'<div style="display: flex; align-items: baseline; gap: 6px; margin: 10px 0 12px 0;">'
            f'<span style="font-family: \'Outfit\', sans-serif; font-size: 38px; font-weight: 900; color: {TEXT_DARK}; line-height: 1;">'
            f'{pm_sys}<span style="color: {ORANGE_PEACH}; font-weight: 700; margin: 0 3px;">/</span>{pm_dia}</span>'
            f'<span style="font-size: 12.5px; font-weight: 700; color: #8D99AE; text-transform: uppercase;">mmHg</span>'
            f'</div>'
            f'<div style="display: flex; align-items: center; justify-content: space-between; padding-top: 10px; border-top: 1px dashed #FFE0D3; font-size: 12px;">'
            f'<span style="color: {TEXT_MUTED}; font-weight: 600;">💓 <b>{pm_pulse}</b> bpm</span>'
            f'<span style="background: {pm_bg}; color: {pm_col}; font-weight: 800; padding: 3px 10px; border-radius: 12px; font-size: 11.5px;">{pm_lbl}</span>'
            f'<span style="color: {TEXT_MUTED}; font-weight: 600;">🕒 20:30</span>'
            f'</div>'
            f'</div>'
        )
        st.markdown(html_pm, unsafe_allow_html=True)

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # 5. SYMPTÔMES & FACTEURS ORGANISÉS VERTICALEMENT (L'un en dessous de l'autre)
    st.markdown(textwrap.dedent(f"""
    <div style="margin-bottom: 12px;">
        <span style="font-family: 'Outfit', sans-serif; font-size: 20px; font-weight: 800; color: {TEXT_DARK};">
            📝 Enregistrer vos Symptômes & Facteurs du Jour
        </span>
        <div style="font-size: 13px; color: {TEXT_MUTED};">
            Sélectionnez vos ressentis par pastilles — permet au système de relier les variations de tension à votre contexte.
        </div>
    </div>
    """).strip(), unsafe_allow_html=True)

    # BLOC 1 : Symptômes physiques (en haut)
    with st.container(border=True):
        st.markdown("### 🧘 1. Symptômes Physiques Récents")
        st.caption("Avez-vous ressenti l'une de ces sensations aujourd'hui ?")
        symptom_options = [
            "🤕 Maux de tête / Céphalées",
            "💫 Vertiges / Étourdissements",
            "🫀 Oppression thoracique",
            "💓 Palpitations cardiaques",
            "😮‍💨 Essoufflement à l'effort",
            "🥱 Fatigue marquée",
            "✨ Bonne forme / Énergie"
        ]
        selected_symptoms = st.pills(
            "Symptômes physiques",
            options=symptom_options,
            selection_mode="multi",
            key="pills_symptoms",
            label_visibility="collapsed"
        )

    st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)

    # BLOC 2 : Alimentation & Mode de vie (au milieu)
    with st.container(border=True):
        st.markdown("### ☕ 2. Alimentation & Mode de Vie")
        st.caption("Quels facteurs peuvent avoir influencé votre tension ?")
        factor_options = [
            "☕ Prise de café / Caféine",
            "🧂 Repas riche en sel",
            "🍷 Consommation d'alcool",
            "⚡ Période de stress / Anxiété",
            "🌿 Calme & Détente",
            "🏃 Activité sportive récente",
            "💊 Médicaments pris à l'heure",
            "😴 Sommeil court / Mauvaise nuit (<6h)"
        ]
        selected_factors = st.pills(
            "Facteurs de mode de vie",
            options=factor_options,
            selection_mode="multi",
            key="pills_factors",
            label_visibility="collapsed"
        )

    st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)

    # BLOC 3 : Contexte de prise de mesure (en bas)
    with st.container(border=True):
        st.markdown("### 🩺 3. Contexte de Prise de la Mesure")
        st.caption("Précisez le bras et la position utilisés pour votre enregistrement :")
        context_options = [
            "✅ Repos de 5 min respecté",
            "🫲 Bras Gauche utilisé",
            "🫱 Bras Droit utilisé",
            "🪑 Position Assise (dos soutenu)",
            "🛏️ Position Couchée / Allongée",
            "🏷️ Tensiomètre validé médicalement"
        ]
        selected_contexts = st.pills(
            "Contexte de mesure",
            options=context_options,
            selection_mode="multi",
            default=["✅ Repos de 5 min respecté", "🫲 Bras Gauche utilisé"],
            key="pills_context",
            label_visibility="collapsed"
        )

    # Bouton de sauvegarde des tags
    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
    if st.button("💾 Sauvegarder les Symptômes & Facteurs du Jour", use_container_width=True):
        all_tags = (selected_symptoms or []) + (selected_factors or []) + (selected_contexts or [])
        st.session_state["user_tags"] = set(all_tags)
        st.success(f"✔️ Contexte enregistré : {', '.join(all_tags) if all_tags else 'Aucun élément sélectionné'}")
