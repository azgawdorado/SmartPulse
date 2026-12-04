"""
Générateur de Rapport Clinicien PDF (ReportLab)
Génère une synthèse médicale officielle d'une seule page (1 page PDF)
Conforme aux exigences du cahier des charges :
- Moyennes validées (Jour 1 exclu)
- MAPA 24h et baisse nocturne (dipping)
- Score de qualité sur 100
- Mention de dépistage et avertissement officiel
"""

import os
import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)

def generate_clinician_pdf_bytes(report_data: dict, patient_id: str = "PAT_NORMAL", logo_path: str = "assets/bp_logo.png") -> bytes:
    """Génère un rapport clinique d'une seule page en français sous forme de bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=32,
        bottomMargin=32
    )

    styles = getSampleStyleSheet()

    PRIMARY_ORANGE = colors.HexColor("#D84315")
    BG_LIGHT = colors.HexColor("#FFF8F5")
    TEXT_CHARCOAL = colors.HexColor("#2B2D42")
    BORDER_COLOR = colors.HexColor("#FFD3C2")
    ALERT_RED = colors.HexColor("#D32F2F")
    NORMAL_GREEN = colors.HexColor("#2E7D32")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=17,
        leading=21,
        textColor=PRIMARY_ORANGE,
        spaceAfter=2
    )
    section_head = ParagraphStyle(
        'SectionHead',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=PRIMARY_ORANGE,
        spaceBefore=6,
        spaceAfter=4
    )
    cell_style = ParagraphStyle(
        'CellText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=11.5,
        textColor=TEXT_CHARCOAL
    )
    cell_bold = ParagraphStyle(
        'CellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=11.5,
        textColor=TEXT_CHARCOAL
    )
    disclaimer_style = ParagraphStyle(
        'Disclaimer',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#555555")
    )

    elements = []

    # 1. EN-TÊTE DU DOCUMENT
    header_data = [
        [
            Paragraph("<b>SMARTPULSE — RAPPORT CLINICIEN DE SYNTHÈSE</b>", title_style),
            Paragraph(f"<b>Patient :</b> {patient_id}<br/><b>Date :</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}<br/><b>Référentiel :</b> {report_data.get('guideline', 'ESH')}", cell_style)
        ]
    ]
    header_table = Table(header_data, colWidths=[360, 180])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(header_table)
    elements.append(HRFlowable(width="100%", thickness=1.5, color=PRIMARY_ORANGE, spaceAfter=8, spaceBefore=2))

    # 2. RÉSULTAT DU DÉPISTAGE CLINIQUE & SCORE DE QUALITÉ
    screening = report_data.get('screening', {})
    code = screening.get('phenotype_code', 'NORMOTENSION')
    label = screening.get('phenotype_label', 'Normotendu')
    has_crisis = report_data.get('has_critical_crisis_alert', False)

    pheno_bg = colors.HexColor("#FFEBEE") if "HYPERTENSION" in code or has_crisis else colors.HexColor("#E8F5E9")
    pheno_tc = ALERT_RED if "HYPERTENSION" in code or has_crisis else NORMAL_GREEN

    summary_text = (
        f"<b>INDICATEUR DE DÉPISTAGE :</b> <font color='{pheno_tc.hexval()}'><b>{label.upper()}</b></font> &nbsp;|&nbsp; "
        f"<b>Score de Qualité des Données :</b> {report_data.get('quality_score', {}).get('overall_score', 85)}/100 "
        f"({report_data.get('quality_score', {}).get('adherence_grade', 'Bonne')})<br/>"
        f"<i>Mention obligatoire : À discuter avec votre médecin traitant. Ne constitue en aucun cas un diagnostic définitif.</i>"
    )
    pheno_table = Table([[Paragraph(summary_text, cell_style)]], colWidths=[540])
    pheno_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), pheno_bg),
        ('BOX', (0, 0), (-1, -1), 1, pheno_tc),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    elements.append(pheno_table)
    elements.append(Spacer(1, 6))

    # 3. MOYENNES DE L'AUTOMESURE À DOMICILE (Jour 1 Exclu)
    elements.append(Paragraph("<b>1. Protocole d'Automesure à Domicile (7 Jours • Jour 1 Exclu)</b>", section_head))
    home = report_data.get('home', {})
    var = report_data.get('variability', {})

    home_table_data = [
        [
            Paragraph("<b>Paramètre Clinique</b>", cell_bold),
            Paragraph("<b>Systolique (mmHg)</b>", cell_bold),
            Paragraph("<b>Diastolique (mmHg)</b>", cell_bold),
            Paragraph("<b>Pouls (bpm)</b>", cell_bold),
            Paragraph("<b>Seuil Cible ESH</b>", cell_bold)
        ],
        [
            Paragraph("Moyenne Validée Domicile (Jours 2 à 7)", cell_style),
            Paragraph(f"<b>{home.get('mean_sys_global', 0):.1f}</b>", cell_style),
            Paragraph(f"<b>{home.get('mean_dia_global', 0):.1f}</b>", cell_style),
            Paragraph(f"{home.get('mean_pulse', 70):.0f}", cell_style),
            Paragraph("&lt; 135 / 85 mmHg", cell_style)
        ],
        [
            Paragraph("Moyenne Matin (AM au lever)", cell_style),
            Paragraph(f"{home.get('mean_sys_am', 0):.1f}", cell_style),
            Paragraph(f"{home.get('mean_dia_am', 0):.1f}", cell_style),
            Paragraph("-", cell_style),
            Paragraph("Pic matinal &lt; 50 mmHg", cell_style)
        ],
        [
            Paragraph("Moyenne Soir (PM avant dîner)", cell_style),
            Paragraph(f"{home.get('mean_sys_pm', 0):.1f}", cell_style),
            Paragraph(f"{home.get('mean_dia_pm', 0):.1f}", cell_style),
            Paragraph("-", cell_style),
            Paragraph("-", cell_style)
        ],
        [
            Paragraph("Variabilité & Hémodynamique", cell_style),
            Paragraph(f"Écart-type : ±{var.get('home_sd_sys', 0):.1f} (CV : {var.get('home_cv_sys', 0):.1f}%)", cell_style),
            Paragraph(f"Écart-type : ±{var.get('home_sd_dia', 0):.1f}", cell_style),
            Paragraph(f"PP : {home.get('mean_pp', 0):.1f}", cell_style),
            Paragraph(f"PAM : {home.get('mean_map', 0):.1f} mmHg", cell_style)
        ]
    ]

    t_home = Table(home_table_data, colWidths=[185, 95, 95, 65, 100])
    t_home.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BG_LIGHT),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    elements.append(t_home)
    elements.append(Spacer(1, 6))

    # 4. COMPARAISON MAPA SUR 24 HEURES (si disponible)
    mapa = report_data.get('mapa')
    elements.append(Paragraph("<b>2. Mesure Ambulatoire de la Pression Artérielle sur 24h (MAPA)</b>", section_head))

    if mapa:
        dip = mapa.get('dipping', {})
        mapa_table_data = [
            [
                Paragraph("<b>Période MAPA</b>", cell_bold),
                Paragraph("<b>Systolique (mmHg)</b>", cell_bold),
                Paragraph("<b>Diastolique (mmHg)</b>", cell_bold),
                Paragraph("<b>Seuil Recommandé</b>", cell_bold),
                Paragraph("<b>Profil de Baisse Nocturne</b>", cell_bold)
            ],
            [
                Paragraph("Moyenne 24h (48 prises)", cell_style),
                Paragraph(f"{mapa.get('mean_sys_24h', 0):.1f}", cell_style),
                Paragraph(f"{mapa.get('mean_dia_24h', 0):.1f}", cell_style),
                Paragraph("&lt; 130 / 80 mmHg", cell_style),
                Paragraph(f"Statut : <b>{dip.get('category_label', 'Normal')}</b>", cell_style)
            ],
            [
                Paragraph("Moyenne Diurne (Jour 07h-22h)", cell_style),
                Paragraph(f"{mapa.get('mean_sys_day', 0):.1f}", cell_style),
                Paragraph(f"{mapa.get('mean_dia_day', 0):.1f}", cell_style),
                Paragraph("&lt; 135 / 85 mmHg", cell_style),
                Paragraph(f"Baisse : <b>{dip.get('dipping_percentage_sys', 0):+.1f}%</b>", cell_style)
            ],
            [
                Paragraph("Moyenne Nocturne (Nuit 22h-07h)", cell_style),
                Paragraph(f"{mapa.get('mean_sys_night', 0):.1f}", cell_style),
                Paragraph(f"{mapa.get('mean_dia_night', 0):.1f}", cell_style),
                Paragraph("&lt; 120 / 70 mmHg", cell_style),
                Paragraph(f"{dip.get('clinical_risk_description', 'Physiologique')[:32]}...", cell_style)
            ]
        ]
        t_mapa = Table(mapa_table_data, colWidths=[185, 75, 75, 90, 115])
        t_mapa.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), BG_LIGHT),
            ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(t_mapa)
    else:
        elements.append(Paragraph("<i>Aucune donnée MAPA 24h fournie. Évaluation réalisée sur la base de l'automesure tensionnelle.</i>", cell_style))

    elements.append(Spacer(1, 6))

    # 5. AUDIT DE QUALITÉ & ANOMALIES
    elements.append(Paragraph("<b>3. Audit de Fiabilité & Détection d'Anomalies</b>", section_head))
    anom_list = report_data.get('anomalies', [])
    anom_text = ""
    if anom_list:
        anom_items = [f"• [{a.get('severity')}] {a.get('anomaly_type')} : {a.get('explanation')}" for a in anom_list[:3]]
        anom_text = "<br/>".join(anom_items)
    else:
        anom_text = "• Aucune valeur aberrante, saut brutal de tension ou crise hypertensive détectée."

    q_score = report_data.get('quality_score', {})
    q_notes = "<br/>".join([f"• {n}" for n in q_score.get('feedback_notes', [])[:2]])

    audit_table = Table([
        [
            Paragraph(f"<b>Adhérence au Protocole :</b><br/>{q_notes}", cell_style),
            Paragraph(f"<b>Radar de Sécurité :</b><br/>{anom_text}", cell_style)
        ]
    ], colWidths=[270, 270])
    audit_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FAFAFA")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(audit_table)
    elements.append(Spacer(1, 8))

    # 6. AVERTISSEMENT LÉGAL IMPOSÉ
    disclaimer_text = (
        "<b>AVERTISSEMENT MÉDICAL DÉONTOLOGIQUE :</b> Ce rapport est généré à titre indicatif d'aide au suivi "
        "et ne constitue PAS un diagnostic médical. Tous les indicateurs doivent faire l'objet d'une interprétation "
        "par un médecin ou cardiologue diplômé conformément aux recommandations officielles ESH / AHA."
    )
    elements.append(Paragraph(disclaimer_text, disclaimer_style))

    doc.build(elements)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
