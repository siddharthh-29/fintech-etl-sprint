from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_screener_endpoint():
  response = client.get("/api/v1/screener?min_roe=10")
  assert response.status_code == 200
  assert "data" in response.json()