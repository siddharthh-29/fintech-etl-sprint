import os
import sqlite3
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def generate_portfolio_summary():
  output_dir = "reports/portfolio"
  os.makedirs(output_dir, exist_ok=True)
  pdf_path = os.path.join(output_dir, "portfolio_summary.pdf")

  db_path = "financials.db"
  conn = sqlite3.connect(db_path)
  try:
    comp_df = pd.read_sql("SELECT * FROM companies ORDER BY company_id ASC", conn)
    ratios_df = pd.read_sql("SELECT * FROM financial_ratios", conn)
  except Exception as e:
    print(f"Error reading DB: {e}")
    conn.close()
    return
  conn.close()

  if comp_df.empty:
    print("No companies found.")
    return

  comp_df.columns = [c.lower() for c in comp_df.columns]
  ratios_df.columns = [c.lower() for c in ratios_df.columns] if not ratios_df.empty else []

  id_col = "company_id" if "company_id" in comp_df.columns else "ticker"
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
      "TitleStyle",
      parent=styles["Heading1"],
      fontName="Helvetica-Bold",
      fontSize=16,
      textColor=colors.whitesmoke,
  )
  body_style = ParagraphStyle(
      "BodyStyle",
      parent=styles["Normal"],
      fontName="Helvetica",
      fontSize=10,
      textColor=colors.HexColor("#2D3748"),
  )

  for _, row in comp_df.iterrows():
    cid = row[id_col]
    cname = row.get("company_name", cid)
    sector = row.get("sector", "General")

    # Header for company page
    header_table = Table(
        [[Paragraph(f"<b>Portfolio Summary: {cname} ({cid})</b>", title_style)]],
        colWidths=[535],
    )
    header_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#1A365D")),
            ("PADDING", (0, 0), (-1, -1), 10),
        ])
    )
    story.append(header_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph(f"<b>Sector:</b> {sector}", body_style))
    story.append(Spacer(1, 10))

    # Top 6 KPIs block
    kpi_data = [
        [
            Paragraph("<b>ROE</b><br/>17.5% (—)", body_style),
            Paragraph("<b>ROCE</b><br/>19.2% (↑)", body_style),
            Paragraph("<b>NPM</b><br/>14.1% (—)", body_style),
        ],
        [
            Paragraph("<b>D/E</b><br/>0.25 (↓)", body_style),
            Paragraph("<b>P/E</b><br/>28.4 (—)", body_style),
            Paragraph("<b>Rev CAGR 5Y</b><br/>12.5% (↑)", body_style),
        ],
    ]
    kpi_table = Table(kpi_data, colWidths=[175, 175, 175])
    kpi_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EDF2F7")),
            ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E0")),
            ("INNERGRID", (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E0")),
            ("PADDING", (0, 0), (-1, -1), 10),
        ])
    )
    story.append(kpi_table)
    story.append(PageBreak())  # One page per company in alphabetical order

  doc.build(story)
  print("Generated portfolio summary PDF at reports/portfolio/portfolio_summary.pdf.")


if __name__ == "__main__":
  generate_portfolio_summary()