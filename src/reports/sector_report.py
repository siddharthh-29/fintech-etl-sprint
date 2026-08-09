import os
import sqlite3
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def generate_sector_report(sector_name, output_dir="reports/sector"):
  os.makedirs(output_dir, exist_ok=True)
  # Safe filename for sector
  safe_name = sector_name.replace("/", "_").replace(" ", "_")
  pdf_path = os.path.join(output_dir, f"{safe_name}_report.pdf")

  db_path = "financials.db"
  conn = sqlite3.connect(db_path)
  try:
    comp_df = pd.read_sql("SELECT * FROM companies", conn)
    ratios_df = pd.read_sql("SELECT * FROM financial_ratios", conn)
  except Exception as e:
    print(f"Database error for sector {sector_name}: {e}")
    conn.close()
    return False
  conn.close()

  for df_item in [comp_df, ratios_df]:
    if not df_item.empty:
      df_item.columns = [c.lower() for c in df_item.columns]

  comp_key = "company_id" if "company_id" in comp_df.columns else "ticker"
  ratio_key = "company_id" if "company_id" in ratios_df.columns else "ticker"

  if not comp_df.empty and not ratios_df.empty:
    merged = pd.merge(
        ratios_df,
        comp_df,
        left_on=ratio_key,
        right_on=comp_key,
        how="inner",
        suffixes=("", "_comp"),
    )
  else:
    return False

  sector_data = merged[merged["sector"].astype(str).str.upper() == sector_name.upper()]
  if sector_data.empty:
    return False

  # Document setup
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
  section_style = ParagraphStyle(
      "SectionStyle",
      parent=styles["Heading2"],
      fontName="Helvetica-Bold",
      fontSize=12,
      textColor=colors.HexColor("#1A365D"),
      spaceBefore=10,
      spaceAfter=6,
  )
  body_style = ParagraphStyle(
      "BodyStyle",
      parent=styles["Normal"],
      fontName="Helvetica",
      fontSize=8,
      leading=11,
      textColor=colors.HexColor("#2D3748"),
  )

  # Header
  header_table = Table(
      [[Paragraph(f"<b>Sector Analytics Report: {sector_name}</b>", title_style)]],
      colWidths=[535],
  )
  header_table.setStyle(
      TableStyle([
          ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#1A365D")),
          ("PADDING", (0, 0), (-1, -1), 10),
      ])
  )
  story.append(header_table)
  story.append(Spacer(1, 10))

  story.append(Paragraph("Sector Constituent Benchmarking Matrix", section_style))

  # Build table of companies in sector
  table_rows = [[
      Paragraph("<b>Company ID</b>", body_style),
      Paragraph("<b>ROE (%)</b>", body_style),
      Paragraph("<b>ROCE (%)</b>", body_style),
      Paragraph("<b>NPM (%)</b>", body_style),
      Paragraph("<b>D/E</b>", body_style),
      Paragraph("<b>P/E</b>", body_style),
      Paragraph("<b>Rev CAGR</b>", body_style),
  ]]

  for _, row in sector_data.drop_duplicates(subset=[comp_key]).iterrows():
    table_rows.append([
        Paragraph(str(row.get(comp_key, "")), body_style),
        Paragraph(f"{row.get('roe', 0):.1f}", body_style),
        Paragraph(f"{row.get('roce', 0):.1f}", body_style),
        Paragraph(f"{row.get('npm', 0):.1f}", body_style),
        Paragraph(f"{row.get('debt_to_equity', 0):.2f}", body_style),
        Paragraph(f"{row.get('pe', 0):.1f}", body_style),
        Paragraph(f"{row.get('revenue_cagr_5yr', 0):.1f}", body_style),
    ])

  sector_table = Table(
      table_rows, colWidths=[85, 75, 75, 75, 75, 75, 75]
  )
  sector_table.setStyle(
      TableStyle([
          ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
          ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
          ("PADDING", (0, 0), (-1, -1), 5),
      ])
  )
  story.append(sector_table)

  doc.build(story)
  return True


def batch_generate_sectors():
  db_path = "financials.db"
  if not os.path.exists(db_path):
    return

  conn = sqlite3.connect(db_path)
  comp_df = pd.read_sql("SELECT * FROM companies", conn)
  conn.close()

  if comp_df.empty or "sector" not in comp_df.columns:
    return

  sectors = comp_df["sector"].dropna().unique()
  for sec in sectors:
    generate_sector_report(sec)

  print(f"Generated sector reports for {len(sectors)} sectors in reports/sector/.")


if __name__ == "__main__":
  batch_generate_sectors()