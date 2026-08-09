from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_list_companies():
  response = client.get("/api/v1/companies")
  assert response.status_code == 200
  data = response.json()
  assert "count" in data
  assert "data" in data


def test_company_profile_not_found():
  response = client.get("/api/v1/companies/INVALID_TICKER_999")
  assert response.status_code == 404