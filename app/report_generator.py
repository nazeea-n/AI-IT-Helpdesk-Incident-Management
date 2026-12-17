"""
Report Generation module using ReportLab.
Generates enterprise PDF reports summarizing IT helpdesk performance, ticket distributions, SLA compliance, and top incidents.
"""

import os
from datetime import datetime
import pandas as pd
from typing import Dict, Any, Tuple

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.units import inch
from reportlab.graphics.shapes import Drawing, String
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.legends import Legend

from app.database import get_dashboard_metrics, get_all_tickets
from app.sla_manager import evaluate_sla_status

PALETTE = ['#2563EB', '#16A34A', '#F59E0B', '#DC2626', '#7C3AED', '#0891B2', '#DB2777', '#64748B']
PRIORITY_COLORS = {'Critical': '#DC2626', 'High': '#F97316', 'Medium': '#F59E0B', 'Low': '#16A34A'}


def _pie_chart(title, labels_counts, width=250, height=150):
    """Pie chart with legend (label + count)."""
    d = Drawing(width, height)
    d.add(String(width / 2, height - 12, title, textAnchor='middle', fontName='Helvetica-Bold', fontSize=10,
                 fillColor=colors.HexColor('#0F172A')))
    if not labels_counts:
        d.add(String(width / 2, height / 2, "No data", textAnchor='middle', fontSize=9))
        return d
    pie = Pie()
    pie.x, pie.y, pie.width, pie.height = 10, 15, 95, 95
    pie.data = [c for _, c in labels_counts]
    pie.labels = None
    pie.slices.strokeColor = colors.white
    pie.slices.strokeWidth = 1
    for i in range(len(labels_counts)):
        pie.slices[i].fillColor = colors.HexColor(PALETTE[i % len(PALETTE)])
    d.add(pie)
    legend = Legend()
    legend.x, legend.y = 125, height - 32
    legend.dx = legend.dy = 7
    legend.fontName, legend.fontSize = 'Helvetica', 8
    legend.boxAnchor = 'nw'
    legend.columnMaximum = 10
    legend.deltay = 10
    legend.alignment = 'right'
    legend.colorNamePairs = [
        (colors.HexColor(PALETTE[i % len(PALETTE)]), f"{n} ({c})") for i, (n, c) in enumerate(labels_counts)
    ]
    d.add(legend)
    return d


def _bar_chart(title, labels_counts, bar_colors=None, width=250, height=150):
    """Vertical bar chart with count labels above each bar."""
    d = Drawing(width, height)
    d.add(String(width / 2, height - 12, title, textAnchor='middle', fontName='Helvetica-Bold', fontSize=10,
                 fillColor=colors.HexColor('#0F172A')))
    if not labels_counts:
        d.add(String(width / 2, height / 2, "No data", textAnchor='middle', fontSize=9))
        return d
    bc = VerticalBarChart()
    bc.x, bc.y, bc.width, bc.height = 30, 28, width - 45, height - 60
    bc.data = [[c for _, c in labels_counts]]
    bc.categoryAxis.categoryNames = [(n if len(n) <= 10 else n[:9] + '.') for n, _ in labels_counts]
    bc.categoryAxis.labels.fontSize = 7
    bc.categoryAxis.labels.angle = 0
    bc.valueAxis.valueMin = 0
    bc.valueAxis.valueMax = max(c for _, c in labels_counts) + 2
    bc.valueAxis.labels.fontSize = 7
    bc.barLabelFormat = '%d'
    bc.barLabels.nudge = 7
    bc.barLabels.fontSize = 8
    bc.bars.strokeColor = None
    bc.barWidth = 12
    for i, (n, _) in enumerate(labels_counts):
        col = (bar_colors or {}).get(n, PALETTE[i % len(PALETTE)])
        bc.bars[(0, i)].fillColor = colors.HexColor(col)
    d.add(bc)
    return d


def generate_pdf_report(reports_dir: str = None, db_path: str = None) -> Tuple[str, str]:
    """
    Generate an executive PDF report using ReportLab based on real SQLite database metrics.
    Returns: (filepath, filename)
    """
    if reports_dir is None:
        reports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports")
    os.makedirs(reports_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"IT_Helpdesk_Incident_Report_{timestamp}.pdf"
    filepath = os.path.join(reports_dir, filename)

    metrics = get_dashboard_metrics(db_path=db_path) if db_path else get_dashboard_metrics()
    df = get_all_tickets(db_path=db_path) if db_path else get_all_tickets()

    # Calculate analytics for PDF
    total = metrics["total_tickets"]
    open_cnt = metrics["open_tickets"]
    in_prog = metrics["in_progress_tickets"]
    resolved = metrics["resolved_tickets"]
    high_crit = metrics["high_critical_tickets"]

    # Real SLA compliance: share of tickets NOT breached (resolved late or overdue while active)
    sla_ok = 0
    for _, r in df.iterrows():
        res = evaluate_sla_status(r["created_at"], r["sla_deadline"], r["status"], r.get("resolved_at"))
        if not res["is_breached"]:
            sla_ok += 1
    sla_compliance_pct = round((sla_ok / total * 100), 1) if total > 0 else 100.0

    # Build ReportLab Document
    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom Paragraph Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#64748B'),
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=13,
        leading=16,
        textColor=colors.HexColor('#0F172A'),
        spaceBefore=12,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        'BodyText',
        parent=styles['Normal'],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155')
    )

    elements = []

    # Document Header
    elements.append(Paragraph("AI IT Helpdesk & Incident Management Report", title_style))
    elements.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Environment: Enterprise Operations", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CBD5E1'), spaceAfter=15))

    # Metric Cards Summary Table
    summary_data = [
        ["Total Incidents", "Open", "In Progress", "Resolved", "High/Critical", "SLA Compliance"],
        [str(total), str(open_cnt), str(in_prog), str(resolved), str(high_crit), f"{sla_compliance_pct}%"]
    ]

    summary_table = Table(summary_data, colWidths=[1.15 * inch] * 6)
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#F8FAFC')),
        ('TEXTCOLOR', (0, 1), (-1, 1), colors.HexColor('#0F172A')),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, 1), 11),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0, 1), (-1, 1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 8),
    ]))

    elements.append(summary_table)
    elements.append(Spacer(1, 15))

    # Charts
    elements.append(Paragraph("Visual Analytics", heading_style))
    if not df.empty:
        cat_pairs = [(str(k), int(v)) for k, v in df["category"].value_counts().items()]
        status_pairs = [(str(k), int(v)) for k, v in df["status"].value_counts().items()]
        prio_order = [p for p in ["Critical", "High", "Medium", "Low"] if p in set(df["priority"])]
        prio_pairs = [(p, int((df["priority"] == p).sum())) for p in prio_order]
        dept_pairs = [(str(k), int(v)) for k, v in df["department"].value_counts().head(6).items()]
    else:
        cat_pairs = status_pairs = prio_pairs = dept_pairs = []

    charts_table = Table(
        [
            [_pie_chart("Incidents by Category", cat_pairs), _bar_chart("Incidents by Priority", prio_pairs, PRIORITY_COLORS)],
            [_pie_chart("Incidents by Status", status_pairs), _bar_chart("Top Departments by Incidents", dept_pairs)],
        ],
        colWidths=[3.6 * inch, 3.6 * inch],
    )
    charts_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ]))
    elements.append(charts_table)
    elements.append(Spacer(1, 15))

    # Category Breakdown
    elements.append(Paragraph("Incident Distribution by Category", heading_style))
    if not df.empty:
        cat_counts = df["category"].value_counts().reset_index()
        cat_counts.columns = ["Category", "Count"]
        cat_data = [["Category", "Incident Count", "% of Total"]]
        for _, r in cat_counts.iterrows():
            pct = round((r["Count"] / total) * 100, 1) if total > 0 else 0
            cat_data.append([str(r["Category"]), str(r["Count"]), f"{pct}%"])
    else:
        cat_data = [["Category", "Incident Count", "% of Total"], ["No Data", "0", "0%"]]

    cat_table = Table(cat_data, colWidths=[3.0 * inch, 2.0 * inch, 1.9 * inch])
    cat_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#334155')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F1F5F9')])
    ]))

    elements.append(cat_table)
    elements.append(Spacer(1, 15))

    # Recent High & Critical Priority Incidents Table
    elements.append(Paragraph("High & Critical Priority Incidents Log", heading_style))
    high_crit_df = df[df["priority"].isin(["High", "Critical"])]
    elements.append(Paragraph(f"Showing all {len(high_crit_df)} High and Critical incidents.", body_style))
    elements.append(Spacer(1, 6))

    inc_data = [["Ticket ID", "Title", "Category", "Priority", "Status"]]
    if not high_crit_df.empty:
        for _, r in high_crit_df.iterrows():
            title_p = Paragraph(str(r["title"]), body_style)
            inc_data.append([str(r["ticket_id"]), title_p, str(r["category"]), str(r["priority"]), str(r["status"])])
    else:
        inc_data.append(["N/A", "No High or Critical Incidents", "N/A", "N/A", "N/A"])

    inc_table = Table(inc_data, colWidths=[1.1 * inch, 2.4 * inch, 1.5 * inch, 0.9 * inch, 0.9 * inch])
    inc_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#475569')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]), )
    inc_table.repeatRows = 1

    elements.append(inc_table)
    elements.append(Spacer(1, 20))

    # Footer note
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#E2E8F0'), spaceAfter=8))
    elements.append(Paragraph("Confidential - Automated Report generated by AI-Powered IT Helpdesk & Incident Management System.", subtitle_style))

    # Build Document
    doc.build(elements)
    return filepath, filename
