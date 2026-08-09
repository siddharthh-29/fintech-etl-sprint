from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_sectors_endpoint():
  response = client.get("/api/v1/sectors")
  assert response.status_code == 200
  assert "sectors" in response.json()