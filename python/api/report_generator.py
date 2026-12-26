from io import BytesIO
from html import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    KeepTogether,
)

from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart


# ==========================================
# MOTORGUARD - PDF REPORT GENERATOR
# ==========================================

DARK_BLUE = colors.HexColor("#172337")
BLUE = colors.HexColor("#2563EB")
LIGHT_BLUE = colors.HexColor("#EAF1FF")
LIGHT_GREY = colors.HexColor("#F1F5F9")
DARK_GREY = colors.HexColor("#475569")
RED = colors.HexColor("#DC2626")
GREEN = colors.HexColor("#15803D")


def format_date(value):
    if not value:
        return "Not available"

    return value.strftime("%d %B %Y, %H:%M")


def create_styles():
    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="ReportTitle",
            parent=styles["Title"],
            fontSize=22,
            leading=28,
            textColor=DARK_BLUE,
            alignment=TA_CENTER,
            spaceAfter=5,
        )
    )

    styles.add(
        ParagraphStyle(
            name="Subtitle",
            parent=styles["Normal"],
            fontSize=9,
            textColor=DARK_GREY,
            alignment=TA_CENTER,
            spaceAfter=18,
        )
    )

    styles.add(
        ParagraphStyle(
            name="SectionHeading",
            parent=styles["Heading2"],
            fontSize=13,
            leading=17,
            textColor=DARK_BLUE,
            spaceBefore=12,
            spaceAfter=8,
        )
    )

    styles.add(
        ParagraphStyle(
            name="SmallText",
            parent=styles["Normal"],
            fontSize=8,
            leading=11,
            textColor=DARK_GREY,
        )
    )

    return styles


def create_document(buffer):
    return SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="MotorGuard Predictive Maintenance Report",
        author="MotorGuard",
    )


def add_page_footer(canvas, document):
    canvas.saveState()

    canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
    canvas.line(
        18 * mm,
        14 * mm,
        192 * mm,
        14 * mm,
    )

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(DARK_GREY)

    canvas.drawString(
        18 * mm,
        9 * mm,
        "MotorGuard | Predictive Maintenance System",
    )

    canvas.drawRightString(
        192 * mm,
        9 * mm,
        f"Page {document.page}",
    )

    canvas.restoreState()


def create_table(data, widths=None):
    table = Table(
        data,
        colWidths=widths,
        repeatRows=1,
        hAlign="LEFT",
    )

    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), DARK_BLUE),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("LEADING", (0, 0), (-1, -1), 11),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_GREY]),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )

    return table


# ==========================================
# INDIVIDUAL ASSESSMENT REPORT
# ==========================================

def generate_individual_report(prediction):
    buffer = BytesIO()
    document = create_document(buffer)
    styles = create_styles()

    probability = float(prediction.failure_probability) * 100
    is_failure = int(prediction.prediction) == 1

    status_color = RED if is_failure else GREEN

    story = []

    story.append(
        Paragraph("MOTORGUARD", styles["ReportTitle"])
    )

    story.append(
        Paragraph(
            "INDIVIDUAL MACHINE ASSESSMENT REPORT",
            styles["Subtitle"],
        )
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=BLUE,
            spaceAfter=15,
        )
    )

    story.append(
        Paragraph("Assessment Summary", styles["SectionHeading"])
    )

    summary_data = [
        ["Assessment ID", str(prediction.id)],
        ["Assessment date", format_date(prediction.created_at)],
        ["Machine type", f"Type {prediction.machine_type}"],
        ["Prediction status", prediction.status],
        ["Failure probability", f"{probability:.2f}%"],
        ["Decision threshold", "55%"],
    ]

    summary_table = Table(
        summary_data,
        colWidths=[55 * mm, 115 * mm],
    )

    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), LIGHT_BLUE),
                ("TEXTCOLOR", (0, 0), (0, -1), DARK_BLUE),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
                ("TEXTCOLOR", (1, 3), (1, 3), status_color),
                ("FONTNAME", (1, 3), (1, 3), "Helvetica-Bold"),
            ]
        )
    )

    story.append(summary_table)
    story.append(Spacer(1, 12))

    story.append(
        Paragraph("Machine Operating Measurements", styles["SectionHeading"])
    )

    measurement_data = [
        ["Measurement", "Recorded value"],
        ["Air temperature", f"{prediction.air_temperature:.2f} K"],
        ["Process temperature", f"{prediction.process_temperature:.2f} K"],
        ["Rotational speed", f"{prediction.rotational_speed:.2f} rpm"],
        ["Torque", f"{prediction.torque:.2f} Nm"],
        ["Tool wear", f"{prediction.tool_wear:.2f} minutes"],
        ["Machine type", f"Type {prediction.machine_type}"],
    ]

    story.append(
        create_table(
            measurement_data,
            widths=[85 * mm, 85 * mm],
        )
    )

    story.append(
        Paragraph("Failure Probability", styles["SectionHeading"])
    )

    probability_data = [
        ["Predicted probability", "Decision threshold"],
        [f"{probability:.2f}%", "55.00%"],
    ]

    story.append(
        create_table(
            probability_data,
            widths=[85 * mm, 85 * mm],
        )
    )

    story.append(Spacer(1, 12))

    story.append(
        Paragraph("Maintenance Assessment", styles["SectionHeading"])
    )

    if is_failure:
        recommendation = (
            "The model has flagged this machine as having a potential "
            "failure risk. Arrange a maintenance inspection and review "
            "its operating conditions. This prediction is an early-warning "
            "assessment and should be verified by qualified maintenance personnel."
        )
    else:
        recommendation = (
            "The model has classified this assessment as normal operation. "
            "Continue routine monitoring and follow the manufacturer's "
            "recommended maintenance schedule. A normal prediction does "
            "not guarantee that the machine is free from faults."
        )

    story.append(
        Paragraph(
            escape(recommendation),
            styles["Normal"],
        )
    )

    story.append(Spacer(1, 18))

    story.append(
        Paragraph(
            "Model: XGBoost | Decision threshold: 0.55",
            styles["SmallText"],
        )
    )

    story.append(
        Paragraph(
            "Disclaimer: This report contains model-generated predictions "
            "based on the supplied measurements. It is not a substitute for "
            "physical inspection or professional engineering judgement.",
            styles["SmallText"],
        )
    )

    document.build(
        story,
        onFirstPage=add_page_footer,
        onLaterPages=add_page_footer,
    )

    buffer.seek(0)
    return buffer.getvalue()


# ==========================================
# HISTORICAL ASSESSMENT REPORT
# ==========================================

def generate_historical_report(predictions):
    buffer = BytesIO()
    document = create_document(buffer)
    styles = create_styles()

    story = []

    total = len(predictions)

    failures = sum(
        1 for item in predictions
        if int(item.prediction) == 1
    )

    normal = total - failures

    average_probability = (
        sum(
            float(item.failure_probability) * 100
            for item in predictions
        ) / total
        if total else 0
    )

    failure_rate = (
        (failures / total) * 100
        if total else 0
    )

    story.append(
        Paragraph("MOTORGUARD", styles["ReportTitle"])
    )

    story.append(
        Paragraph(
            "HISTORICAL MACHINE ASSESSMENT REPORT",
            styles["Subtitle"],
        )
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=BLUE,
            spaceAfter=15,
        )
    )

    story.append(
        Paragraph("Executive Summary", styles["SectionHeading"])
    )

    summary_data = [
        ["Metric", "Result"],
        ["Total assessments", str(total)],
        ["Normal assessments", str(normal)],
        ["Potential failures", str(failures)],
        ["Failure rate", f"{failure_rate:.2f}%"],
        ["Average failure probability", f"{average_probability:.2f}%"],
    ]

    story.append(
        create_table(
            summary_data,
            widths=[100 * mm, 70 * mm],
        )
    )

    story.append(
        Paragraph("Machine Type Analysis", styles["SectionHeading"])
    )

    machine_rows = [
        ["Machine type", "Assessments", "Potential failures", "Normal"]
    ]

    machine_counts = []

    for machine_type in ["L", "M", "H"]:
        machine_records = [
            item for item in predictions
            if item.machine_type == machine_type
        ]

        machine_failures = sum(
            1 for item in machine_records
            if int(item.prediction) == 1
        )

        machine_normal = len(machine_records) - machine_failures

        machine_rows.append(
            [
                f"Type {machine_type}",
                str(len(machine_records)),
                str(machine_failures),
                str(machine_normal),
            ]
        )

        machine_counts.append(
            (len(machine_records), machine_failures)
        )

    story.append(
        create_table(
            machine_rows,
            widths=[42 * mm, 40 * mm, 48 * mm, 40 * mm],
        )
    )

    story.append(
        Paragraph("Assessment Volume by Machine Type", styles["SectionHeading"])
    )

    if total > 0:
        drawing = Drawing(460, 220)

        chart = VerticalBarChart()
        chart.x = 45
        chart.y = 35
        chart.height = 150
        chart.width = 350

        chart.data = [
            [item[0] for item in machine_counts],
            [item[1] for item in machine_counts],
        ]

        chart.categoryAxis.categoryNames = [
            "Type L",
            "Type M",
            "Type H",
        ]

        chart.categoryAxis.labels.boxAnchor = "ne"
        chart.categoryAxis.labels.dy = -5

        chart.valueAxis.valueMin = 0
        chart.valueAxis.valueMax = max(
            1,
            max(
                [item[0] for item in machine_counts]
                + [item[1] for item in machine_counts]
            ) * 1.2,
        )
        chart.valueAxis.valueStep = max(
            1,
            int(chart.valueAxis.valueMax / 5),
        )

        chart.bars[0].fillColor = BLUE
        chart.bars[1].fillColor = RED

        chart.groupSpacing = 10
        chart.barSpacing = 3

        drawing.add(chart)

        story.append(drawing)

        story.append(
            Paragraph(
                "Blue represents total assessments; red represents "
                "potential failures.",
                styles["SmallText"],
            )
        )

    story.append(
        Paragraph("Complete Assessment History", styles["SectionHeading"])
    )

    history_rows = [
        [
            "ID",
            "Date",
            "Machine",
            "Probability",
            "Status",
        ]
    ]

    for item in predictions:
        probability = float(item.failure_probability) * 100

        history_rows.append(
            [
                str(item.id),
                format_date(item.created_at),
                f"Type {item.machine_type}",
                f"{probability:.2f}%",
                item.status,
            ]
        )

    if total == 0:
        history_rows.append(
            ["-", "-", "-", "-", "No assessments recorded"]
        )

    history_table = Table(
        history_rows,
        colWidths=[
            12 * mm,
            52 * mm,
            28 * mm,
            32 * mm,
            46 * mm,
        ],
        repeatRows=1,
    )

    history_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), DARK_BLUE),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_GREY]),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    story.append(history_table)
    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "Model: XGBoost | Decision threshold: 0.55",
            styles["SmallText"],
        )
    )

    story.append(
        Paragraph(
            "Disclaimer: Statistics in this report describe recorded "
            "model assessments. They should not be interpreted as the "
            "actual failure rate of an entire factory or fleet. Model "
            "predictions should be verified through appropriate inspections.",
            styles["SmallText"],
        )
    )

    document.build(
        story,
        onFirstPage=add_page_footer,
        onLaterPages=add_page_footer,
    )

    buffer.seek(0)
    return buffer.getvalue()