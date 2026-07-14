from pathlib import Path

import pandas as pd

from reportlab.lib import colors

from reportlab.lib.styles import getSampleStyleSheet

from reportlab.lib.units import inch

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
)

BASE_DIR = Path(__file__).resolve().parents[2]

logo_path = BASE_DIR / "web" / "static" / "images" / "logo.png"


def create_forecast_pdf(horizon: int):

    csv_path = BASE_DIR / "output" / "predictions.csv"

    df = pd.read_csv(csv_path)

    df = df[df["Forecast Horizon (Days)"] == horizon]

    summary = df[df["Record Type"] == "summary"].iloc[0]

    channels = df[df["Record Type"] == "channel"]

    pdf_path = BASE_DIR / "output" / f"Forecast_{horizon}_Days.pdf"

    doc = SimpleDocTemplate(str(pdf_path))

    styles = getSampleStyleSheet()

    story = []
    if logo_path.exists():
        logo = Image(str(logo_path), width=3 * inch, height=1 * inch)
        logo.hAlign = "CENTER"
        story.append(logo)
        story.append(Spacer(1, 0.1 * inch))
    
    title = Paragraph(
        "<b><font size=22 >AI Marketing Forecast Report</font></b>",
        styles["Title"],
    )
    story.append(title)

    story.append(
        Paragraph(
            f"<b>{horizon}-Day Forecast</b>",
            styles["Heading3"],
        )
    )

    story.append(Spacer(1, 0.25 * inch))

    story.append(
        Paragraph(
            "<b>Executive Summary</b>",
            styles["Heading2"],
        )
    )

    story.append(
        Paragraph(
            str(summary.get("AI Causal Summary", "")),
            styles["BodyText"],
        )
    )

    story.append(Spacer(1, 0.2 * inch))

    story.append(
        Paragraph(
            "<b>Key KPIs</b>",
            styles["Heading2"],
        )
    )

    story.append(
        Paragraph(
            f"""
Revenue: ₹ {summary["Revenue Forecast"]:,.0f}<br/>
Spend: ₹ {summary["Spend Forecast"]:,.0f}<br/>
ROAS: {summary["ROAS Forecast"]}<br/>
""",
            styles["BodyText"],
        )
    )

    story.append(Spacer(1, 0.2 * inch))

    story.append(
        Paragraph(
            "<b>Recommended Actions</b>",
            styles["Heading2"],
        )
    )

    actions = str(
        summary.get(
            "AI Recommended Actions",
            "",
        )
    ).split("|")

    for a in actions:
        story.append(
            Paragraph(
                "• " + a.strip(),
                styles["BodyText"],
            )
        )

    story.append(Spacer(1, 0.2 * inch))

    story.append(
        Paragraph(
            "<b>Operational Risks</b>",
            styles["Heading2"],
        )
    )

    risks = str(
        summary.get(
            "AI Operational Risks",
            "",
        )
    ).split("|")

    for r in risks:
        story.append(
            Paragraph(
                "• " + r.strip(),
                styles["BodyText"],
            )
        )

    story.append(Spacer(1, 0.3 * inch))

    story.append(
        Paragraph(
            "<b>Channel Forecasts</b>",
            styles["Heading2"],
        )
    )

    data = [
        [
            "Channel",
            "Revenue",
            "Spend",
            "ROAS",
            "Contribution %",
        ]
    ]

    for _, row in channels.iterrows():
        data.append(
            [
                row["Channel"],
                f"₹ {row['Revenue Forecast']:,.0f}",
                f"₹ {row['Spend Forecast']:,.0f}",
                row["ROAS Forecast"],
                f"{row['Revenue Contribution (%)']:.2f}%",
            ]
        )

    table = Table(data)

    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
            ]
        )
    )

    story.append(table)

    story.append(Spacer(1, 0.4 * inch))

    story.append(
        Paragraph(
            "<font color='grey'>Generated automatically by ADREV-AI</font>",
            styles["Italic"],
        )
    )

    doc.build(story)

    return pdf_path
