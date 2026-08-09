import json
import os
from src.api.main import app

os.makedirs("docs", exist_ok=True)
with open("docs/openapi.json", "w") as f:
  json.dump(app.openapi(), f, indent=2)
print("Exported OpenAPI specification to docs/openapi.json")