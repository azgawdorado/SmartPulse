# -*- coding: utf-8 -*-
"""
Page de Recommandations Cliniques
Présentation entièrement verticale et aérée (aucun découpage gauche/droite).
Aucun terme d'intelligence artificielle ou de machine learning n'est utilisé.
Intègre :
- Résultat du dépistage clinique officiel (ESH / AHA)
- Matrice décisionnelle clinique à 4 cadrans
- Score de qualité et de conformité au protocole (/100)
- Détection d'anomalies cliniques et radar de sécurité
- Analyse du profil de baisse nocturne (dipping)
- Conseils hygiéno-diététiques et guide d'échange avec le médecin
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import textwrap
from .theme import (
    ORANGE_PRIMARY, ORANGE_BURNT, ORANGE_PEACH, ORANGE_AMBER,
    ORANGE_PALE, ORANGE_LIGHT, TEXT_DARK, TEXT_MUTED, CARD_BORDER
)
from .data_service import execute_clinical_analysis

def render_phenotype_scatter_matrix(home_sys: float, ref_sys: float, guideline: str = "ESH"):
    """Affiche la matrice décisionnelle clinique à 4 cadrans en français."""
    th_home = 135 if guideline == "ESH" else 130
    th_ref = 135 if guideline == "ESH" else 130

    fig = go.Figure()

    # Les 4 cadrans colorés
    # Cadran 1 (Bas Gauche) : Normotendu
    fig.add_shape(type="rect", x0=100, y0=100, x1=th_home, y1=th_ref,
                  fillcolor="rgba(76, 175, 80, 0.12)", line=dict(width=0), layer="below")
    # Cadran 2 (Haut Gauche) : Effet Blouse Blanche
    fig.add_shape(type="rect", x0=100, y0=th_ref, x1=th_home, y1=180,
                  fillcolor="rgba(255, 193, 7, 0.15)", line=dict(width=0), layer="below")
    # Cadran 3 (Bas Droite) : Hypertension Masquée
    fig.add_shape(type="rect", x0=th_home, y0=100, x1=180, y1=th_ref,
                  fillcolor="rgba(255, 112, 67, 0.18)", line=dict(width=0), layer="below")
    # Cadran 4 (Haut Droite) : Hypertension Soutenue
    fig.add_shape(type="rect", x0=th_home, y0=th_ref, x1=180, y1=180,
                  fillcolor="rgba(211, 47, 47, 0.15)", line=dict(width=0), layer="below")

    # Lignes de seuils
    fig.add_vline(x=th_home, line_dash="dash", line_color=ORANGE_BURNT, line_width=1.5,
                  annotation_text=f"Seuil Domicile ({th_home})", annotation_position="top left")
    fig.add_hline(y=th_ref, line_dash="dash", line_color=ORANGE_BURNT, line_width=1.5,
                  annotation_text=f"Seuil Référence ({th_ref})", annotation_position="bottom right")

    # Position du patient
    fig.add_trace(go.Scatter(
        x=[home_sys],
        y=[ref_sys],
        mode='markers+text',
        marker=dict(size=18, color=ORANGE_BURNT, symbol="diamond", line=dict(width=3, color="#FFFFFF")),
        text=["Votre Position"],
        textposition="top center",
        textfont=dict(size=13, color=TEXT_DARK, family="Plus Jakarta Sans"),
        name="Patient"
    ))

    # Étiquettes explicatives des 4 cadrans
    fig.add_annotation(x=117, y=117, text="<b>NORMOTENDU</b><br><span style='font-size:10.5px;'>Normal partout</span>", showarrow=False, font=dict(color="#2E7D32", size=11))
    fig.add_annotation(x=117, y=155, text="<b>EFFET BLOUSE BLANCHE</b><br><span style='font-size:10.5px;'>Élevé en cabinet, normal à la maison</span>", showarrow=False, font=dict(color="#E65100", size=11))
    fig.add_annotation(x=155, y=117, text="<b>HYPERTENSION MASQUÉE</b><br><span style='font-size:10.5px;'>Normal en cabinet, élevé à la maison</span>", showarrow=False, font=dict(color="#D84315", size=11))
    fig.add_annotation(x=155, y=155, text="<b>HYPERTENSION SOUTENUE</b><br><span style='font-size:10.5px;'>Élevé à domicile et en cabinet</span>", showarrow=False, font=dict(color="#C62828", size=11))

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='#FFFFFF',
        margin=dict(l=20, r=20, t=20, b=20),
        xaxis=dict(title="Moyenne Systolique Domicile Validée (mmHg)", range=[105, 175], gridcolor='#FFE5DC'),
        yaxis=dict(title="Moyenne de Référence / MAPA Jour (mmHg)", range=[105, 175], gridcolor='#FFE5DC'),
        height=350,
        showlegend=False
    )
    return fig

def render_insights_page():
    """Rendu de la page Recommandations Cliniques : organisation entièrement verticale."""
    df_home = st.session_state.get("df_home", pd.DataFrame())
    df_mapa = st.session_state.get("df_mapa", pd.DataFrame())
    guideline = st.session_state.get("guideline", "ESH")

    st.markdown(textwrap.dedent(f"""
    <div style="margin-bottom: 18px;">
        <span style="font-family: 'Outfit', sans-serif; font-size: 24px; font-weight: 800; color: {TEXT_DARK};">
            Recommandations Cliniques & Dépistage
        </span>
        <div style="font-size: 13.5px; color: {TEXT_MUTED}; margin-top: 3px;">
            Dépistage fondé sur les recommandations officielles ESH / AHA, score de conformité du suivi et conseils hygiéno-diététiques.
        </div>
    </div>
    """).strip(), unsafe_allow_html=True)

    if df_home.empty:
        st.warning("Aucune mesure disponible pour établir les recommandations. Veuillez enregistrer des relevés ou charger un profil de test.")
        return

    report = execute_clinical_analysis(df_home, df_mapa if not df_mapa.empty else None, guideline=guideline)
    if not report:
        st.error("Impossible de générer l'analyse clinique sur les données fournies.")
        return

    # Alerte d'urgence en cas de crise hypertensive
    if report.has_critical_crisis_alert:
        st.error(f"🚨 **ALERTE DE SÉCURITÉ CLINIQUE :** {report.safety_message}")

    # 1. PHÉNOTYPE CLINIQUE PRINCIPAL
    phenotype = report.screening
    pheno_color_map = {
        "NORMOTENSION": ("#2E7D32", "#E8F5E9", "🟢"),
        "BLOUSE_BLANCHE": ("#E65100", "#FFF3E0", "🟡"),
        "HYPERTENSION_MASQUEE": ("#D84315", "#FBE9E7", "🟠"),
        "HYPERTENSION_SOUTENUE": ("#C62828", "#FFEBEE", "🔴"),
        "ELEVATION_DOMICILE": ("#D84315", "#FBE9E7", "🟠")
    }
    p_color, p_bg, p_icon = pheno_color_map.get(phenotype.phenotype_code, (ORANGE_BURNT, ORANGE_PALE, "🩺"))

    with st.container(border=True):
        st.markdown(textwrap.dedent(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 20px; line-height: 1;">{p_icon}</span>
                <span style="font-family: 'Outfit', sans-serif; font-size: 18px; font-weight: 800; color: {p_color};">
                    {phenotype.phenotype_label}
                </span>
            </div>
            <span style="font-family: 'Outfit', sans-serif; font-size: 12px; font-weight: 700; background: {p_bg}; color: {p_color}; padding: 4px 12px; border-radius: 12px; border: 1.2px solid {p_color}44;">
                Référentiel {guideline}
            </span>
        </div>
        <div style="font-size: 14px; color: {TEXT_DARK}; line-height: 1.6; margin-top: 6px; padding-bottom: 10px;">
            {phenotype.clinical_explanation}
        </div>
        """).strip(), unsafe_allow_html=True)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 2. MATRICE CLINIQUE À 4 CADRANS (Pleine largeur verticale)
    with st.container(border=True):
        st.markdown(textwrap.dedent(f"""
        <div style="margin-bottom: 6px;">
            <div style="font-weight: 800; font-size: 16px; color: {TEXT_DARK};">
                🎯 Matrice Clinique de Dépistage à 4 Cadrans
            </div>
            <div style="font-size: 13px; color: {TEXT_MUTED};">
                Croise la moyenne validée à domicile avec la mesure de référence (MAPA diurne ou mesure en cabinet).
            </div>
        </div>
        """).strip(), unsafe_allow_html=True)

        ref_sys_val = report.mapa.mean_systolic_day if report.mapa else 125.0
        fig_mat = render_phenotype_scatter_matrix(
            home_sys=report.home.mean_systolic_global,
            ref_sys=ref_sys_val,
            guideline=guideline
        )
        st.plotly_chart(fig_mat, use_container_width=True)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 3. SCORE DE QUALITÉ ET CONFORMITÉ DU PROTOCOLE (Pleine largeur verticale)
    q = report.quality_score

    pct_comp = min(100, max(0, int(round((q.completeness_score / 40.0) * 100))))
    pct_spac = min(100, max(0, int(round((q.spacing_score / 25.0) * 100))))
    pct_dig = min(100, max(0, int(round((q.digit_preference_score / 15.0) * 100))))
    pct_plaus = min(100, max(0, int(round((q.plausibility_score / 20.0) * 100))))

    # Nuance d'orange clair chaleureuse et harmonieuse pour rester dans le thème
    bar_color = "linear-gradient(90deg, #FFA07A 0%, #FF7A45 100%)"

    with st.container(border=True):
        st.markdown(textwrap.dedent(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;">
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="font-size: 20px; line-height: 1;">📋</span>
                <span style="font-family: Outfit, sans-serif; font-size: 17px; font-weight: 800; color: {TEXT_DARK};">
                    Score de Qualité et Fiabilité des Données
                </span>
            </div>
            <span style="font-family: Outfit, sans-serif; font-size: 11.5px; font-weight: 700; color: {TEXT_MUTED}; background: {ORANGE_PALE}; padding: 3px 10px; border-radius: 10px; border: 1px solid #FFE0D3;">
                PROTOCOLE 7 JOURS ESH
            </span>
        </div>
        <div style="display: flex; align-items: center; gap: 28px; flex-wrap: wrap; padding: 4px 4px 10px 4px;">
            <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; min-width: 140px; text-align: center; border-right: 1.5px solid #FFE5DC; padding-right: 24px;">
                <div style="width: 90px; height: 90px; border-radius: 50%; background: radial-gradient(circle, #FFFFFF 50%, #FFF8F5 100%); border: 3.5px solid #FF8A65; display: flex; flex-direction: column; align-items: center; justify-content: center; box-shadow: 0 4px 14px rgba(216, 67, 21, 0.08);">
                    <div style="font-family: Outfit, sans-serif; font-size: 30px; font-weight: 900; color: {ORANGE_BURNT}; line-height: 1;">{q.overall_score}</div>
                    <div style="font-size: 11px; font-weight: 700; color: #8D99AE; text-transform: uppercase;">/ 100</div>
                </div>
                <div style="margin-top: 8px;">
                    <span style="background: #FFF3E0; color: {ORANGE_BURNT}; font-size: 11.5px; font-weight: 800; padding: 3px 12px; border-radius: 10px; border: 1.2px solid #FFD3C2;">
                        Adhérence {q.adherence_grade}
                    </span>
                </div>
            </div>
            <div style="flex: 1; min-width: 280px; display: flex; flex-direction: column; gap: 11px;">
                <div>
                    <div style="display: flex; justify-content: space-between; font-size: 12.5px; margin-bottom: 3px;">
                        <span style="font-weight: 600; color: {TEXT_DARK};">🎯 Complétude des relevés (28 prises)</span>
                        <span style="font-weight: 800; color: {ORANGE_BURNT}; font-family: Outfit, sans-serif;">{q.completeness_score} / 40 pts</span>
                    </div>
                    <div style="width: 100%; height: 7px; background: #FFF0EB; border-radius: 4px; overflow: hidden;">
                        <div style="width: {pct_comp}%; height: 100%; background: {bar_color}; border-radius: 4px;"></div>
                    </div>
                </div>
                <div>
                    <div style="display: flex; justify-content: space-between; font-size: 12.5px; margin-bottom: 3px;">
                        <span style="font-weight: 600; color: {TEXT_DARK};">⏱️ Espacement des prises (1 min de repos)</span>
                        <span style="font-weight: 800; color: {ORANGE_BURNT}; font-family: Outfit, sans-serif;">{q.spacing_score} / 25 pts</span>
                    </div>
                    <div style="width: 100%; height: 7px; background: #FFF0EB; border-radius: 4px; overflow: hidden;">
                        <div style="width: {pct_spac}%; height: 100%; background: {bar_color}; border-radius: 4px;"></div>
                    </div>
                </div>
                <div>
                    <div style="display: flex; justify-content: space-between; font-size: 12.5px; margin-bottom: 3px;">
                        <span style="font-weight: 600; color: {TEXT_DARK};">🎲 Absence de biais d'arrondi (zéro terminal)</span>
                        <span style="font-weight: 800; color: {ORANGE_BURNT}; font-family: Outfit, sans-serif;">{q.digit_preference_score} / 15 pts</span>
                    </div>
                    <div style="width: 100%; height: 7px; background: #FFF0EB; border-radius: 4px; overflow: hidden;">
                        <div style="width: {pct_dig}%; height: 100%; background: {bar_color}; border-radius: 4px;"></div>
                    </div>
                </div>
                <div>
                    <div style="display: flex; justify-content: space-between; font-size: 12.5px; margin-bottom: 3px;">
                        <span style="font-weight: 600; color: {TEXT_DARK};">🩺 Plausibilité physiologique des mesures</span>
                        <span style="font-weight: 800; color: {ORANGE_BURNT}; font-family: Outfit, sans-serif;">{q.plausibility_score} / 20 pts</span>
                    </div>
                    <div style="width: 100%; height: 7px; background: #FFF0EB; border-radius: 4px; overflow: hidden;">
                        <div style="width: {pct_plaus}%; height: 100%; background: {bar_color}; border-radius: 4px;"></div>
                    </div>
                </div>
            </div>
        </div>
        """).strip(), unsafe_allow_html=True)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 4. RADAR DE SÉCURITÉ ET ANOMALIES CLINIQUES (Pleine largeur verticale)
    ANOMALY_LABELS_FR = {
        "CRISE_HYPERTENSIVE": "Crise Hypertensive Sévère",
        "SAUT_BRUTAL": "Variation Brutale de Tension",
        "PRESSION_PULSEE_ELARGIE": "Pression Pulsée Élargie",
        "PRESSION_PULSEE_PINCEE": "Pression Pulsée Pincée",
        "HYPOTENSION_SEVERE": "Hypotension Sévère",
        "OUTLIER_STATISTIQUE": "Mesure Atypique"
    }

    with st.container(border=True):
        st.markdown(textwrap.dedent(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="font-size: 20px; line-height: 1;">&#9888;&#65039;</span>
                <span style="font-family: Outfit, sans-serif; font-size: 17px; font-weight: 800; color: {TEXT_DARK};">
                    Détection des Anomalies & Radar de Sécurité
                </span>
            </div>
            <span style="font-family: Outfit, sans-serif; font-size: 12px; font-weight: 700; color: {ORANGE_BURNT}; background: {ORANGE_PALE}; padding: 4px 12px; border-radius: 12px; border: 1px solid #FFE0D3;">
                {len(report.anomalies)} signalement(s)
            </span>
        </div>
        """).strip(), unsafe_allow_html=True)

        if report.anomalies:
            for a in report.anomalies[:4]:
                sev_color = "#D32F2F" if a.severity == "CRITIQUE" else "#F57C00"
                sev_label_fr = "URGENCE CRITIQUE" if a.severity == "CRITIQUE" else ("ALERTE" if a.severity == "ALERTE" else "ATTENTION")
                type_label_fr = ANOMALY_LABELS_FR.get(a.anomaly_type, a.anomaly_type.replace('_', ' '))
                st.markdown(textwrap.dedent(f"""
                <div style="background: #FFF9F6; border-left: 4px solid {sev_color}; padding: 10px 14px; border-radius: 0 10px 10px 0; margin-bottom: 8px;">
                    <div style="font-size: 13px; font-weight: 700; color: {sev_color};">
                        [{sev_label_fr}] {type_label_fr} • {a.systolic}/{a.diastolic} mmHg
                    </div>
                    <div style="font-size: 12px; color: {TEXT_DARK}; margin-top: 2px;">{a.explanation}</div>
                </div>
                """).strip(), unsafe_allow_html=True)
        else:
            st.success("✔️ Aucune anomalie clinique critique, saut brutal ou valeur aberrante détectée.")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 5. RYTHME NOCTURNE & DIPPING (Pleine largeur verticale)
    DIP_LABELS_FR = {
        "Extreme Dipper": "Baisse nocturne excessive (> 20%)",
        "Dipper normal": "Baisse nocturne physiologique (10 à 20%)",
        "Non-Dipper": "Absence de baisse nocturne (0 à 10%)",
        "Reverse Dipper (Riser)": "Inversion de rythme (Nuit > Jour)"
    }

    with st.container(border=True):
        if report.mapa:
            dip = report.mapa.dipping
            dip_label_fr = DIP_LABELS_FR.get(dip.category_label, dip.category_label)
            dip_color = "#2E7D32" if "normal" in dip.category_label.lower() else ("#E65100" if "non-dipper" in dip.category_label.lower() else "#D84315")
            dip_bg = "#E8F5E9" if "normal" in dip.category_label.lower() else "#FFF3E0"

            st.markdown(textwrap.dedent(f"""
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="font-size: 20px; line-height: 1;">🌙</span>
                    <span style="font-family: 'Outfit', sans-serif; font-size: 17px; font-weight: 800; color: {TEXT_DARK};">
                        Profil de Baisse Nocturne (Dipping MAPA 24h)
                    </span>
                </div>
                <span style="font-family: 'Outfit', sans-serif; font-size: 12px; font-weight: 700; color: {dip_color}; background: {dip_bg}; padding: 4px 12px; border-radius: 12px; border: 1.2px solid {dip_color}44;">
                    {dip_label_fr}
                </span>
            </div>
            <div style="display: flex; align-items: center; gap: 20px; flex-wrap: wrap; padding: 4px 0 8px 0;">
                <div style="background: #FFF9F6; border: 1.2px solid #FFE0D3; border-radius: 14px; padding: 12px 18px; text-align: center; min-width: 140px;">
                    <div style="font-size: 11px; font-weight: 600; color: {TEXT_MUTED}; margin-bottom: 2px;">Baisse Nocturne</div>
                    <div style="font-family: 'Outfit', sans-serif; font-size: 22px; font-weight: 800; color: {dip_color};">
                        {dip.dipping_percentage_sys:+.1f}%
                    </div>
                </div>
                <div style="flex: 1; min-width: 260px;">
                    <div style="font-size: 13.5px; font-weight: 700; color: {TEXT_DARK}; margin-bottom: 6px;">
                        Interprétation Clinique : <span style="font-weight: 500; color: {TEXT_MUTED};">{dip.clinical_risk_description}</span>
                    </div>
                    <div style="display: flex; gap: 12px; font-size: 12px; color: {TEXT_MUTED};">
                        <span style="background: #FFFFFF; border: 1px solid #FFE0D3; padding: 4px 12px; border-radius: 10px;">
                            ☀️ <b>Moyenne Jour :</b> {report.mapa.mean_systolic_day:.1f} mmHg
                        </span>
                        <span style="background: #FFFFFF; border: 1px solid #FFE0D3; padding: 4px 12px; border-radius: 10px;">
                            🌙 <b>Moyenne Nuit :</b> {report.mapa.mean_systolic_night:.1f} mmHg
                        </span>
                    </div>
                </div>
            </div>
            """).strip(), unsafe_allow_html=True)
        else:
            st.markdown(textwrap.dedent(f"""
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                <span style="font-size: 20px; line-height: 1;">🌙</span>
                <span style="font-family: 'Outfit', sans-serif; font-size: 17px; font-weight: 800; color: {TEXT_DARK};">
                    Profil de Baisse Nocturne (Dipping MAPA 24h)
                </span>
            </div>
            <div style="font-size: 13px; color: {TEXT_MUTED};">
                💡 Chargez un fichier MAPA 24h pour calculer le pourcentage de baisse nocturne (dipping) et le risque cardiovasculaire associé.
            </div>
            """).strip(), unsafe_allow_html=True)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 6. RECOMMANDATIONS HYGIÉNO-DIÉTÉTIQUES (Pleine largeur verticale avec onglets aérés)
    with st.container(border=True):
        st.markdown("### 💡 Conseils Hygiéno-Diététiques Personnalisés")
        rec_tab1, rec_tab2, rec_tab3, rec_tab4 = st.tabs([
            "🥗 Nutrition DASH & Sel",
            "🏃 Activité Physique",
            "🧘 Gestion du Stress",
            "🩺 Questions pour votre Médecin"
        ])

        with rec_tab1:
            st.markdown("""
            - 🧂 **Limiter l'apport en sel à < 2 000 mg/jour** (environ 1 cuillère à café rase). Privilégiez les herbes aromatiques et épices.
            - 🍌 **Augmenter le potassium alimentaire** (légumes verts, bananes, légumineuses) qui favorise l'élimination du sodium et détend les parois vasculaires.
            - 🥑 **Régime de type DASH :** Abondant en fruits, légumes, céréales complètes et produits laitiers allégés en matières grasses.
            """)

        with rec_tab2:
            st.markdown("""
            - 🚶 **150 minutes d'activité aérobie modérée par semaine** (ex : 30 minutes de marche rapide 5 jours par semaine).
            - 🏊 La pratique physique régulière réduit la tension artérielle au repos de 5 à 8 mmHg en moyenne.
            - ⚠️ Évitez les efforts isométriques intenses et brutaux (port de charges lourdes) sans avis médical préalable si votre tension est > 160 mmHg.
            """)

        with rec_tab3:
            st.markdown("""
            - 🌬️ **Respiration résonante lente :** 6 cycles par minute pendant 10 minutes chaque jour apaise le système nerveux sympathique.
            - ☕ **Modérer le café et les excitants :** Éviter toute prise dans les 60 minutes précédant une mesure tensionnelle.
            - 🛌 **Qualité du sommeil :** Viser 7 à 8 heures de repos. Le manque chronique de sommeil est fréquemment lié à une absence de baisse nocturne.
            """)

        with rec_tab4:
            st.markdown(f"""
            Voici des questions types à poser lors de votre prochaine consultation :
            1. *"Docteur, ma moyenne validée à domicile est de **{report.home.mean_systolic_global:.0f}/{report.home.mean_diastolic_global:.0f} mmHg**. Est-elle conforme à mes objectifs ?"*
            2. *"Le dépistage indique un profil évoquant **{phenotype.phenotype_label}**. Faut-il programmer une MAPA ambulatoire de confirmation ?"*
            3. *"Ma tension du matin est de **{report.home.mean_systolic_am:.0f} mmHg** contre **{report.home.mean_systolic_pm:.0f} mmHg** le soir. Ce pic matinal nécessite-t-il une adaptation ?"*
            """)

    # 7. AVERTISSEMENT LÉGAL OFFICIEL
    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
    st.info(f"⚖️ **AVERTISSEMENT MÉDICAL LÉGAL :** {report.legal_disclaimer}")
