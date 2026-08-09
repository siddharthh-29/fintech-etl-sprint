import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer


def generate_analyst_guide():
  os.makedirs("docs", exist_ok=True)
  pdf_path = "docs/analyst_guide.pdf"

  doc = SimpleDocTemplate(
      pdf_path,
      pagesize=A4,
      rightMargin=36,
      leftMargin=36,
      topMargin=36,
      bottomMargin=36,
  )
  story = []
  styles = getSampleStyleSheet()

  title_style = ParagraphStyle(
      "GuideTitle",
      parent=styles["Heading1"],
      fontName="Helvetica-Bold",
      fontSize=20,
      textColor=colors.HexColor("#1A365D"),
      spaceAfter=10,
  )
  h2_style = ParagraphStyle(
      "GuideH2",
      parent=styles["Heading2"],
      fontName="Helvetica-Bold",
      fontSize=14,
      textColor=colors.HexColor("#2B6CB0"),
      spaceBefore=12,
      spaceAfter=6,
  )
  body_style = ParagraphStyle(
      "GuideBody",
      parent=styles["Normal"],
      fontName="Helvetica",
      fontSize=10,
      leading=14,
      textColor=colors.HexColor("#2D3748"),
      spaceAfter=6,
  )

  # Page 1: Title & Executive Overview
  story.append(
      Paragraph("Nifty 100 Financial Analytics Platform", title_style)
  )
  story.append(Paragraph("Institutional Analyst User Guide (Version 1.0)", h2_style))
  story.append(
      Paragraph(
          "Welcome to the Nifty 100 Financial Analytics platform. This guide"
          " outlines the complete workflows for utilizing the Streamlit"
          " interactive dashboard, querying the FastAPI endpoints, running"
          " machine learning cluster analytics, and generating professional PDF"
          " equity research reports.",
          body_style,
      )
  )
  story.append(Spacer(1, 15))

  story.append(Paragraph("1. Streamlit Interactive Dashboard", h2_style))
  story.append(
      Paragraph(
          "The platform provides an 8-screen institutional dashboard covering"
          " executive overview, multi-year P&L, balance sheet trends, peer"
          " percentiles, and advanced screening tools. Launch the dashboard"
          " locally via: <code>streamlit run src/dashboard/app.py</code>",
          body_style,
      )
  )
  story.append(PageBreak())

  # Page 2: FastAPI & API Endpoints
  story.append(Paragraph("2. REST API & OpenAPI Documentation", h2_style))
  story.append(
      Paragraph(
          "The backend FastAPI application exposes 16 robust endpoints under the"
          " <code>/api/v1</code> prefix. You can inspect the interactive"
          " documentation at <code>http://127.0.0.1:8000/docs</code>.",
          body_style,
      )
  )
  story.append(
      Paragraph(
          "Example cURL request to check system health:<br/>"
          "<code>curl -X GET 'http://127.0.0.1:8000/api/v1/health'</code>",
          body_style,
      )
  )
  story.append(PageBreak())

  # Page 3: PDF Tearsheets & Analytics
  story.append(Paragraph("3. PDF Tearsheet Generation & ML Clustering", h2_style))
  story.append(
      Paragraph(
          "Batch generation of institutional equity tearsheets is handled via"
          " ReportLab. Run <code>python src/reports/tearsheet.py</code> to"
          " compile all PDF tearsheets into <code>reports/tearsheets/</code>.",
          body_style,
      )
  )
  story.append(
      Paragraph(
          "Machine learning clustering categorises companies into 5 financial"
          " archetypes using StandardScaler normalization and sector-median"
          " imputation.",
          body_style,
      )
  )
  story.append(PageBreak())

  # Page 4: Troubleshooting & Support
  story.append(Paragraph("4. Troubleshooting Common Issues", h2_style))
  story.append(
      Paragraph(
          "• <b>Database Missing Error:</b> Ensure <code>financials.db</code>"
          " exists in the root directory by rerunning the data pipeline ETL"
          " scripts.<br/>• <b>Port Conflicts:</b> If port 8000 or 8501 is"
          " occupied, restart services specifying alternate ports.",
          body_style,
      )
  )

  doc.build(story)
  print("Generated docs/analyst_guide.pdf successfully.")


if __name__ == "__main__":
  generate_analyst_guide()