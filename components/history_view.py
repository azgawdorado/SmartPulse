"""
Page d'Historique & Tendances Visuelles (Plotly)
Interface entièrement en français :
- Courbe de tendance sur 7 jours avec seuils ESH/AHA et exclusion du Jour 1
- Comparaison Matin (AM) vs Soir (PM)
- Distribution et dispersion de la tension (Boîtes à moustaches)
- Profil nycthéméral MAPA sur 24h
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime
import textwrap
from .theme import (
    ORANGE_PRIMARY, ORANGE_BURNT, ORANGE_PEACH, ORANGE_AMBER,
    ORANGE_LIGHT, ORANGE_PALE, TEXT_DARK, TEXT_MUTED, CARD_BORDER
)
from .data_service import execute_clinical_analysis

def render_history_page():
    """Rendu de l'historique et des graphiques de tendances."""
    df_home = st.session_state.get("df_home", pd.DataFrame())
    df_mapa = st.session_state.get("df_mapa", pd.DataFrame())
    guideline = st.session_state.get("guideline", "ESH")

    st.markdown(textwrap.dedent(f"""
    <div style="margin-bottom: 18px;">
        <span style="font-family: 'Outfit', sans-serif; font-size: 24px; font-weight: 800; color: {TEXT_DARK};">
            Historique & Courbes de Tendances
        </span>
        <div style="font-size: 13.5px; color: {TEXT_MUTED}; margin-top: 3px;">
            Suivi longitudinal de vos mesures à domicile, rythme diurne/nocturne et variabilité tensionnelle.
        </div>
    </div>
    """).strip(), unsafe_allow_html=True)

    if df_home.empty:
        st.warning("Aucun historique de mesure disponible. Veuillez enregistrer des prises ou charger un profil de test.")
        return

    report = execute_clinical_analysis(df_home, df_mapa if not df_mapa.empty else None, guideline=guideline)

    # 1. Cartes de synthèse en haut
    if report:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            with st.container(border=True):
                st.caption("MOYENNE GLOBALE VALIDÉE")
                st.markdown(f"### {report.home.mean_systolic_global:.0f} / {report.home.mean_diastolic_global:.0f} <span style='font-size:13px;color:#888'>mmHg</span>", unsafe_allow_html=True)
                st.caption("Jour 1 exclu du calcul")
        with c2:
            with st.container(border=True):
                st.caption("MOYENNE DU MATIN (AM)")
                st.markdown(f"### {report.home.mean_systolic_am:.0f} / {report.home.mean_diastolic_am:.0f} <span style='font-size:13px;color:#888'>mmHg</span>", unsafe_allow_html=True)
                st.caption("Prise au lever")
        with c3:
            with st.container(border=True):
                st.caption("MOYENNE DU SOIR (PM)")
                st.markdown(f"### {report.home.mean_systolic_pm:.0f} / {report.home.mean_diastolic_pm:.0f} <span style='font-size:13px;color:#888'>mmHg</span>", unsafe_allow_html=True)
                st.caption("Prise avant dîner")
        with c4:
            with st.container(border=True):
                st.caption("VARIABILITÉ (ÉCART-TYPE)")
                st.markdown(f"### ±{report.variability.home_sd_systolic:.1f} <span style='font-size:13px;color:#888'>mmHg</span>", unsafe_allow_html=True)
                st.caption(f"CV Systolique : {report.variability.home_cv_systolic:.1f}%")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 2. Graphique de tendance sur 7 jours
    with st.container(border=True):
        st.markdown(textwrap.dedent(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
            <div style="font-weight: 800; font-size: 16px; color: {TEXT_DARK};">
                📈 Évolution de la Tension à Domicile sur 7 Jours
            </div>
            <span style="font-size: 11.5px; font-weight: 700; color: {ORANGE_BURNT}; background: {ORANGE_PALE}; padding: 3px 10px; border-radius: 10px;">
                Seuil cible domicile : 135 / 85 mmHg
            </span>
        </div>
        """).strip(), unsafe_allow_html=True)

        df_sorted = df_home.sort_values("timestamp").copy()
        df_sorted['timestamp'] = pd.to_datetime(df_sorted['timestamp'])
        first_date = df_sorted['timestamp'].min().date()

        fig_trend = go.Figure()

        # Zone normale cible
        fig_trend.add_hrect(
            y0=0, y1=135,
            fillcolor="rgba(76, 175, 80, 0.06)",
            layer="below", line_width=0
        )

        # Lignes de seuils cliniques
        fig_trend.add_hline(
            y=135, line_dash="dash", line_color="#E65100", line_width=1.5,
            annotation_text="Seuil Systolique Domicile (135 mmHg)", annotation_position="top right"
        )
        fig_trend.add_hline(
            y=85, line_dash="dash", line_color="#FFA726", line_width=1.5,
            annotation_text="Seuil Diastolique Domicile (85 mmHg)", annotation_position="top right"
        )

        # Courbe systolique
        fig_trend.add_trace(go.Scatter(
            x=df_sorted['timestamp'],
            y=df_sorted['systolic'],
            mode='lines+markers',
            name='Systolique (PAS)',
            line=dict(color=ORANGE_PRIMARY, width=3, shape='spline'),
            marker=dict(size=8, color=ORANGE_BURNT, symbol="circle")
        ))

        # Courbe diastolique
        fig_trend.add_trace(go.Scatter(
            x=df_sorted['timestamp'],
            y=df_sorted['diastolic'],
            mode='lines+markers',
            name='Diastolique (PAD)',
            line=dict(color=ORANGE_AMBER, width=2.5, shape='spline'),
            marker=dict(size=7, color=ORANGE_AMBER, symbol="diamond")
        ))

        # Démarcation Jour 1 exclu
        end_of_day1 = datetime.combine(first_date, datetime.min.time()) + pd.Timedelta(days=1)
        fig_trend.add_vline(
            x=end_of_day1, line_dash="dot", line_color="#9E9E9E", line_width=1.5,
            annotation_text="Fin du Jour 1 (Exclu)", annotation_position="top left"
        )

        fig_trend.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(255, 248, 245, 0.5)',
            margin=dict(l=20, r=20, t=20, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            xaxis=dict(gridcolor='#FFE5DC', showline=True, linecolor='#FFCCBC'),
            yaxis=dict(gridcolor='#FFE5DC', showline=True, linecolor='#FFCCBC', title="Pression (mmHg)", range=[50, 190]),
            height=370
        )
        st.plotly_chart(fig_trend, use_container_width=True)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 3. Comparaison Matin vs Soir & Dispersion
    col_g1, col_g2 = st.columns(2, gap="medium")

    with col_g1:
        with st.container(border=True):
            st.markdown("### 🌅 Comparaison Matin (AM) vs Soir (PM)")
            if report:
                am_s = report.home.mean_systolic_am
                pm_s = report.home.mean_systolic_pm
                am_d = report.home.mean_diastolic_am
                pm_d = report.home.mean_diastolic_pm

                fig_bar = go.Figure(data=[
                    go.Bar(name='Systolique', x=['Matin (AM)', 'Soir (PM)'], y=[am_s, pm_s], marker_color=ORANGE_PRIMARY, text=[f"{am_s:.1f}", f"{pm_s:.1f}"], textposition='auto'),
                    go.Bar(name='Diastolique', x=['Matin (AM)', 'Soir (PM)'], y=[am_d, pm_d], marker_color=ORANGE_AMBER, text=[f"{am_d:.1f}", f"{pm_d:.1f}"], textposition='auto')
                ])
                fig_bar.update_layout(
                    barmode='group',
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(255, 248, 245, 0.5)',
                    margin=dict(l=10, r=10, t=10, b=10),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                    yaxis=dict(range=[40, 170], gridcolor='#FFE5DC', title="mmHg"),
                    height=290
                )
                st.plotly_chart(fig_bar, use_container_width=True)
                delta_ampm = am_s - pm_s
                st.caption(f"💡 La tension du matin est **{abs(delta_ampm):.1f} mmHg {'plus élevée' if delta_ampm > 0 else 'plus basse'}** que celle du soir.")

    with col_g2:
        with st.container(border=True):
            st.markdown("### 📊 Dispersion & Écart-Type (Boîtes à moustaches)")
            fig_box = go.Figure()
            fig_box.add_trace(go.Box(
                y=df_sorted['systolic'],
                name='Systolique',
                marker_color=ORANGE_PRIMARY,
                boxpoints='all',
                jitter=0.3,
                pointpos=-1.8
            ))
            fig_box.add_trace(go.Box(
                y=df_sorted['diastolic'],
                name='Diastolique',
                marker_color=ORANGE_AMBER,
                boxpoints='all',
                jitter=0.3,
                pointpos=-1.8
            ))
            fig_box.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(255, 248, 245, 0.5)',
                margin=dict(l=10, r=10, t=10, b=10),
                yaxis=dict(gridcolor='#FFE5DC', title="mmHg"),
                height=290
            )
            st.plotly_chart(fig_box, use_container_width=True)
            st.caption("💡 Les points isolés indiquent d'éventuels pics de stress ou de fatigue.")

    # 4. Profil MAPA 24h
    if not df_mapa.empty:
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(textwrap.dedent(f"""
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                <div style="font-weight: 800; font-size: 16px; color: {TEXT_DARK};">
                    ⏱️ Courbe Nycthémérale de la MAPA sur 24 Heures (Jour vs Nuit)
                </div>
                <span style="font-size: 11.5px; font-weight: 700; color: #2E7D32; background: #E8F5E9; padding: 3px 10px; border-radius: 10px;">
                    48 mesures • Intervalles de 30 min
                </span>
            </div>
            """).strip(), unsafe_allow_html=True)

            df_m = df_mapa.sort_values("timestamp").copy()
            df_m['timestamp'] = pd.to_datetime(df_m['timestamp'])

            fig_mapa = go.Figure()
            fig_mapa.add_trace(go.Scatter(
                x=df_m['timestamp'],
                y=df_m['systolic'],
                mode='lines+markers',
                name='MAPA Systolique',
                line=dict(color='#E65100', width=2.5),
                marker=dict(size=6, color='#BF360C')
            ))
            fig_mapa.add_trace(go.Scatter(
                x=df_m['timestamp'],
                y=df_m['diastolic'],
                mode='lines+markers',
                name='MAPA Diastolique',
                line=dict(color='#FFA726', width=2),
                marker=dict(size=5, color='#F57C00')
            ))

            fig_mapa.add_hline(y=130, line_dash="dash", line_color="#D84315", annotation_text="Limite MAPA 24h (130)")
            fig_mapa.add_hline(y=120, line_dash="dot", line_color="#7B1FA2", annotation_text="Cible Nocturne (<120)")

            fig_mapa.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(255, 248, 245, 0.5)',
                margin=dict(l=20, r=20, t=20, b=20),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                xaxis=dict(gridcolor='#FFE5DC', title="Heure de la journée"),
                yaxis=dict(gridcolor='#FFE5DC', title="mmHg", range=[50, 180]),
                height=330
            )
            st.plotly_chart(fig_mapa, use_container_width=True)
