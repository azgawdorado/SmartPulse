"""
Page de Saisie & Tableau des Mesures (Log Table)
Interface entièrement en français, organisée et épurée.
Permet d'enregistrer les mesures, de consulter le tableau complet avec l'exclusion du Jour 1,
de charger les profils de démonstration du cahier des charges et d'exporter les données.
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, date, time, timedelta
import textwrap
from .theme import (
    ORANGE_PRIMARY, ORANGE_BURNT, ORANGE_PEACH, ORANGE_AMBER,
    ORANGE_PALE, TEXT_DARK, TEXT_MUTED, CARD_BORDER,
    get_bp_classification
)
from .data_service import (
    DEMO_PROFILES, create_initial_patient_dataset,
    add_single_home_reading, generate_anonymized_research_export
)

def render_log_page():
    """Rendu de la page d'enregistrement et du tableau des mesures."""
    guideline = st.session_state.get("guideline", "ESH")
    df_home = st.session_state.get("df_home", pd.DataFrame())
    patient_id = st.session_state.get("patient_id", "PAT_NORMAL")

    st.markdown(textwrap.dedent(f"""
    <div style="margin-bottom: 18px;">
        <span style="font-family: 'Outfit', sans-serif; font-size: 24px; font-weight: 800; color: {TEXT_DARK};">
            Saisie & Tableau des Mesures du Patient
        </span>
        <div style="font-size: 13.5px; color: {TEXT_MUTED}; margin-top: 3px;">
            Enregistrez vos relevés d'automesure selon le protocole médical des 7 jours (2 prises le matin, 2 prises le soir).
        </div>
    </div>
    """).strip(), unsafe_allow_html=True)

    # 1. Profils synthétiques de test
    with st.expander("🧪 Charger un Profil Synthétique de Démonstration (Cahier des Charges)", expanded=False):
        st.markdown("Basculez entre les 4 profils cliniques prévus pour tester le dépistage médical :")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            if st.button("🟢 Profil Normotendu", use_container_width=True):
                h, m = create_initial_patient_dataset("normal", days=7)
                st.session_state["df_home"] = h
                st.session_state["df_mapa"] = m
                st.session_state["patient_id"] = "PAT_NORMAL"
                st.session_state["current_profile"] = "normal"
                st.toast("Profil Normotendu chargé (7 jours + MAPA 24h) !", icon="🟢")
                st.rerun()
        with c2:
            if st.button("🔴 Hypertension Soutenue", use_container_width=True):
                h, m = create_initial_patient_dataset("hypertendu", days=7)
                st.session_state["df_home"] = h
                st.session_state["df_mapa"] = m
                st.session_state["patient_id"] = "PAT_HYPERTENDU"
                st.session_state["current_profile"] = "hypertendu"
                st.toast("Profil Hypertendu soutenu chargé !", icon="🔴")
                st.rerun()
        with c3:
            if st.button("🟡 Effet Blouse Blanche", use_container_width=True):
                h, m = create_initial_patient_dataset("blouse_blanche", days=7)
                st.session_state["df_home"] = h
                st.session_state["df_mapa"] = m
                st.session_state["patient_id"] = "PAT_BLOUSE_BLANCHE"
                st.session_state["current_profile"] = "blouse_blanche"
                st.toast("Profil Effet Blouse Blanche chargé !", icon="🟡")
                st.rerun()
        with c4:
            if st.button("🟠 Hypertension Masquée", use_container_width=True):
                h, m = create_initial_patient_dataset("masquee", days=7)
                st.session_state["df_home"] = h
                st.session_state["df_mapa"] = m
                st.session_state["patient_id"] = "PAT_MASQUEE"
                st.session_state["current_profile"] = "masquee"
                st.toast("Profil Hypertension Masquée chargé !", icon="🟠")
                st.rerun()

    # 2. Formulaire de saisie d'une nouvelle mesure
    with st.container(border=True):
        st.markdown(textwrap.dedent(f"""
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
            <div style="font-weight: 800; font-size: 16px; color: {TEXT_DARK}; display: flex; align-items: center; gap: 8px;">
                <span>✍️</span> <span>Ajouter une Nouvelle Mesure</span>
            </div>
            <span style="font-size: 11.5px; font-weight: 700; color: {ORANGE_BURNT}; background: {ORANGE_PALE}; padding: 3px 10px; border-radius: 10px;">
                Patient Actif : {patient_id}
            </span>
        </div>
        """).strip(), unsafe_allow_html=True)

        with st.form("form_saisie_mesure", clear_on_submit=False):
            col_f1, col_f2, col_f3, col_f4 = st.columns(4)
            with col_f1:
                entry_date = st.date_input("Date de la mesure", value=date.today())
            with col_f2:
                entry_time = st.time_input("Heure", value=datetime.now().time())
            with col_f3:
                period_val = st.selectbox("Période", ["Matin (AM - au réveil)", "Soir (PM - avant dîner)"], index=0)
                period = "AM" if "AM" in period_val else "PM"
            with col_f4:
                reading_num = st.selectbox("Numéro de prise", ["Mesure 1", "Mesure 2 (après 1 min de repos)"], index=0)

            col_s1, col_s2, col_s3 = st.columns(3)
            with col_s1:
                systolic = st.slider("Pression Systolique (mmHg)", min_value=70, max_value=230, value=120, step=1,
                                     help="Chiffre le plus élevé au moment de la contraction cardiaque")
                sys_cls = get_bp_classification(systolic, 80, guideline)
                st.caption(f"Statut : :{sys_cls['color']}[**{sys_cls['label']}**]")
            with col_s2:
                diastolic = st.slider("Pression Diastolique (mmHg)", min_value=40, max_value=140, value=80, step=1,
                                      help="Chiffre le plus bas au moment du relâchement cardiaque")
                dia_cls = get_bp_classification(120, diastolic, guideline)
                st.caption(f"Statut : :{dia_cls['color']}[**{dia_cls['label']}**]")
            with col_s3:
                pulse = st.slider("Pouls / Rythme Cardiaque (BPM)", min_value=40, max_value=160, value=70, step=1)
                st.caption(f"Pression Pulsée (PP) : **{systolic - diastolic}** mmHg")

            # Contexte et étiquettes
            current_tags = list(st.session_state.get("user_tags", ["5min_rest_ok"]))
            tags_input = st.multiselect(
                "Facteurs de contexte associés à cette mesure",
                options=["Repos de 5 min respecté", "Calme", "Café / Caféine", "Repas salé", "Alcool", "Stress", "Activité physique", "Médicament pris", "Bras gauche", "Bras droit", "Maux de tête", "Vertiges"],
                default=[t for t in current_tags if t in ["Repos de 5 min respecté", "Calme", "Médicament pris"]]
            )

            submit_btn = st.form_submit_button("💾 Enregistrer la Mesure dans le Tableau", use_container_width=True)
            if submit_btn:
                entry_dt = datetime.combine(entry_date, entry_time)
                session_count = len(df_home) // 2 + 1 if not df_home.empty else 1
                session_id = f"{patient_id}_S{session_count}"
                context_str = ", ".join(tags_input) if tags_input else "repos_ok"

                updated_df = add_single_home_reading(
                    df_home=df_home,
                    patient_id=patient_id,
                    timestamp=entry_dt,
                    systolic=systolic,
                    diastolic=diastolic,
                    pulse=pulse,
                    period=period,
                    session_id=session_id,
                    context_flags=context_str
                )
                st.session_state["df_home"] = updated_df
                st.success(f"✅ Mesure enregistrée : {systolic}/{diastolic} mmHg (Pouls : {pulse} bpm, {period})")
                st.rerun()

    # 3. Tableau des enregistrements du patient
    with st.container(border=True):
        st.markdown(textwrap.dedent(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
            <span style="font-family: 'Outfit', sans-serif; font-size: 20px; font-weight: 800; color: {TEXT_DARK};">
                📋 Tableau des Enregistrements ({len(df_home)} mesures)
            </span>
        </div>
        """).strip(), unsafe_allow_html=True)

        if df_home.empty:
            st.info("Aucune mesure enregistrée pour l'instant. Utilisez le formulaire ci-dessus ou chargez un profil de démonstration.")
            return

        df_display = df_home.copy()
        df_display['timestamp'] = pd.to_datetime(df_display['timestamp'])
        first_date = df_display['timestamp'].min().date()

        df_display['Date'] = df_display['timestamp'].dt.strftime("%d/%m/%Y")
        df_display['Heure'] = df_display['timestamp'].dt.strftime("%H:%M")
        df_display['Protocole'] = df_display['timestamp'].dt.date.apply(
            lambda d: "❌ Jour 1 (Exclu ESH)" if d == first_date else "✅ Validé (Inclus)"
        )
        df_display['PAM'] = ((2 * df_display['diastolic'] + df_display['systolic']) / 3.0).round(1)
        df_display['PP'] = (df_display['systolic'] - df_display['diastolic']).astype(int)
        df_display['Catégorie'] = df_display.apply(
            lambda r: get_bp_classification(r['systolic'], r['diastolic'], guideline)['label'], axis=1
        )
        df_display['period'] = df_display['period'].map({'AM': 'Matin (AM)', 'PM': 'Soir (PM)'}).fillna(df_display['period'])
        df_display['context_flags'] = df_display['context_flags'].astype(str).str.replace('repos_ok', 'Repos de 5 min respecté')

        # Filtres
        col_filt1, col_filt2, col_filt3 = st.columns([1, 1, 1.5])
        with col_filt1:
            period_filter = st.selectbox("Filtrer par Période", ["Toutes", "Matin (AM) uniquement", "Soir (PM) uniquement"])
        with col_filt2:
            protocol_filter = st.selectbox("Règle du Protocole", ["Tous les Jours", "Jours Validés Uniquement (sans Jour 1)", "Jour 1 Uniquement"])
        with col_filt3:
            search_kw = st.text_input("🔍 Rechercher un tag ou session", placeholder="ex : café, S1, repos_ok")

        filtered_view = df_display.copy()
        if period_filter == "Matin (AM) uniquement":
            filtered_view = filtered_view[filtered_view['period'].str.contains('Matin|AM')]
        elif period_filter == "Soir (PM) uniquement":
            filtered_view = filtered_view[filtered_view['period'].str.contains('Soir|PM')]

        if protocol_filter == "Jours Validés Uniquement (sans Jour 1)":
            filtered_view = filtered_view[filtered_view['timestamp'].dt.date > first_date]
        elif protocol_filter == "Jour 1 Uniquement":
            filtered_view = filtered_view[filtered_view['timestamp'].dt.date == first_date]

        if search_kw:
            filtered_view = filtered_view[
                filtered_view['context_flags'].astype(str).str.contains(search_kw, case=False, na=False) |
                filtered_view['session_id'].astype(str).str.contains(search_kw, case=False, na=False)
            ]

        view_cols = ['Date', 'Heure', 'period', 'session_id', 'systolic', 'diastolic', 'pulse', 'PAM', 'PP', 'Protocole', 'Catégorie', 'context_flags']
        st.dataframe(
            filtered_view[view_cols].sort_values(['Date', 'Heure'], ascending=[False, False]),
            use_container_width=True,
            height=320,
            column_config={
                "Date": st.column_config.TextColumn("Date", width="small"),
                "Heure": st.column_config.TextColumn("Heure", width="small"),
                "period": st.column_config.TextColumn("Période", width="small"),
                "session_id": st.column_config.TextColumn("Session", width="small"),
                "systolic": st.column_config.NumberColumn("Systolique", format="%d mmHg"),
                "diastolic": st.column_config.NumberColumn("Diastolique", format="%d mmHg"),
                "pulse": st.column_config.NumberColumn("Pouls", format="%d bpm"),
                "PAM": st.column_config.NumberColumn("PAM", format="%.1f"),
                "PP": st.column_config.NumberColumn("P. Pulsée", format="%d"),
                "Protocole": st.column_config.TextColumn("Règle Clinique", width="medium"),
                "Catégorie": st.column_config.TextColumn("Statut", width="medium"),
                "context_flags": st.column_config.TextColumn("Symptômes / Contexte", width="large")
            }
        )

        # Boutons d'export et de réinitialisation
        col_exp1, col_exp2, col_exp3 = st.columns([1, 1, 1])
        with col_exp1:
            csv_data = df_home.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Exporter les Données (CSV)",
                data=csv_data,
                file_name=f"{patient_id}_mesures_domicile.csv",
                mime="text/csv",
                use_container_width=True
            )
        with col_exp2:
            anon_df = generate_anonymized_research_export(df_home)
            anon_csv = anon_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="🧬 Export Recherche Anonymisé (CSV)",
                data=anon_csv,
                file_name=f"export_recherche_{patient_id}.csv",
                mime="text/csv",
                use_container_width=True,
                help="Génère un fichier de recherche conforme au RGPD avec identifiant haché et drapeau de consentement."
            )
        with col_exp3:
            if st.button("🗑️ Vider le Tableau", use_container_width=True):
                st.session_state["df_home"] = pd.DataFrame()
                st.toast("Tableau réinitialisé.", icon="🗑️")
                st.rerun()

    # 4. Données MAPA 24h
    with st.expander("⏱️ Mesure Ambulatoire de la Pression Artérielle sur 24h (MAPA)", expanded=False):
        df_mapa = st.session_state.get("df_mapa", pd.DataFrame())
        st.markdown("La MAPA enregistre la tension toutes les 30 minutes pendant 24 heures pour évaluer la baisse nocturne (*dipping*).")
        if not df_mapa.empty:
            st.success(f"Fichier MAPA chargé : **{len(df_mapa)} mesures** sur 24 heures.")
            st.dataframe(df_mapa.head(8), use_container_width=True)
        else:
            st.warning("Aucune MAPA n'est actuellement chargée. Vous pouvez charger un profil synthétique ci-dessus ou importer un fichier.")

        uploaded_mapa = st.file_uploader("Importer un fichier MAPA CSV (colonnes : patient_id, timestamp, systolic, diastolic, pulse)", type=["csv"], key="upload_mapa_file")
        if uploaded_mapa is not None:
            try:
                uploaded_df = pd.read_csv(uploaded_mapa)
                uploaded_df['timestamp'] = pd.to_datetime(uploaded_df['timestamp'])
                st.session_state["df_mapa"] = uploaded_df
                st.success(f"Fichier MAPA importé avec succès ({len(uploaded_df)} mesures) !")
                st.rerun()
            except Exception as e:
                st.error(f"Erreur lors de la lecture du fichier CSV : {e}")
