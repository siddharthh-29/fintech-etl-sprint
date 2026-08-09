import os
from fastapi import APIRouter

router = APIRouter()


@router.get("/companies/{ticker}/documents")
def get_company_documents(ticker: str):
  pdf_path = os.path.join(
      "reports", "tearsheets", f"{ticker.upper()}_tearsheet.pdf"
  )
  is_valid = os.path.exists(pdf_path)
  return {
      "ticker": ticker.upper(),
      "documents": [{
          "document_type": "Annual Tearsheet PDF",
          "file_path": pdf_path,
          "is_url_valid": is_valid,
      }],
  }