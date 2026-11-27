🏛️ Nifty 100 Financial Analytics & Valuation Terminal
![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-teal.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-red.svg)
![Tests](https://img.shields.io/badge/tests-pytest-green.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
An end-to-end financial analytics platform for Nifty 100 equities. It takes raw multi-year financial statements through an ETL pipeline into SQLite, then exposes the data via an interactive Streamlit dashboard, a FastAPI REST service, machine learning analytics, and automated PDF research reports.
> ⚠️ **Disclaimer:** This project is for educational and analytical purposes only. Nothing here is investment advice.
---
📑 Table of Contents
Overview
Key Features
Tech Stack
Architecture
Getting Started
Usage
API Reference
Machine Learning Analytics
Testing
Project Structure
Roadmap
Contributing
License
---
🔎 Overview
Screening fundamentals across 100 large-cap companies usually means juggling spreadsheets. This project consolidates that workflow:
Ingest profit & loss, balance sheet, and financial ratio data.
Clean and store it in an indexed relational database.
Explore it through dashboards, screeners, and peer comparisons.
Serve it programmatically through a documented REST API.
Report on it with auto-generated PDF tearsheets.
---
🚀 Key Features
Area	What it does
ETL Pipeline	Automated ingestion, cleaning, and normalization of multi-year `profit_and_loss`, `balance_sheet`, and `financial_ratios` data into an indexed SQLite database
Streamlit Dashboard	Multi-page workspace: executive summary, company deep-dives, screener presets, peer benchmarking, and capital allocation maps
FastAPI Backend	16 REST endpoints with interactive Swagger docs at `/docs`, CORS support, and structured error handling
ML Analytics	KMeans clustering into 5 financial archetypes, Z-score anomaly detection, and Pearson KPI correlation matrices
PDF Reports	Batch-generated ReportLab tearsheets, sector summaries, and portfolio statistics
---
🧰 Tech Stack
Language: Python 3.11+
Data: SQLite, pandas
Backend: FastAPI, Uvicorn
Frontend: Streamlit
ML: scikit-learn (KMeans), SciPy / NumPy
Reporting: ReportLab
Testing: pytest
<!-- TODO: confirm exact libraries against requirements.txt -->
---
🏗️ Architecture
```text
 Raw financial data
        │
        ▼
 ┌─────────────┐      ┌──────────────┐
 │  ETL layer  │ ───▶ │    SQLite    │
 │ (src/etl)   │      │   database   │
 └─────────────┘      └──────┬───────┘
                             │
        ┌────────────────────┼────────────────────┐
        ▼                    ▼                    ▼
 ┌─────────────┐     ┌──────────────┐     ┌──────────────┐
 │  FastAPI    │     │  Streamlit   │     │  Analytics & │
 │ (src/api)   │     │(src/dashboard)│    │ PDF reports  │
 └─────────────┘     └──────────────┘     └──────────────┘
```
---
⚡ Getting Started
Prerequisites
Python 3.11 or newer
`pip` and (recommended) a virtual environment
Installation
```bash
git clone https://github.com/siddharthh-29/fintech-etl-sprint.git
cd fintech-etl-sprint

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```
Load the Data
```bash
# TODO: replace with your actual ETL entry point
python -m src.etl.main
```
This builds the SQLite database used by every other component.
---
🖥️ Usage
Run the API
```bash
# TODO: confirm module path
uvicorn src.api.main:app --reload
```
Interactive docs: http://127.0.0.1:8000/docs
Run the Dashboard
```bash
# TODO: confirm entry file
streamlit run src/dashboard/app.py
```
Opens at http://localhost:8501
Generate PDF Reports
```bash
# TODO: confirm script name
python -m src.reports.generate_reports
```
Output is written to `reports/`.
---
🔌 API Reference
The API exposes 16 endpoints. Full request/response schemas are available in the Swagger UI (`/docs`) and the OpenAPI spec in `docs/`.
<!-- TODO: add a table of your key endpoints, e.g.
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /companies | List all Nifty 100 companies |
| GET | /companies/{symbol} | Company profile and financials |
---
🤖 Machine Learning Analytics
KMeans clustering: groups companies into 5 financial archetypes based on key ratios.
Anomaly detection: Z-score flagging of unusual metrics versus peers.
Correlation analysis: Pearson correlation matrices across KPIs.
Analysis charts are saved in `reports/`.
---
🧪 Testing
```bash
pytest tests/ -v
```
Test suites cover the API, ETL pipeline, and KPI calculations.
---
📂 Project Structure
```text
fintech-etl-sprint/
├── src/
│   ├── api/            # FastAPI app and routes
│   ├── analytics/      # ML clustering, load testing, KPI models
│   ├── dashboard/      # Streamlit multi-page interface
│   ├── etl/            # Ingestion, cleaning, and loaders
│   └── reports/        # ReportLab PDF generators
├── tests/              # Pytest suites (API, ETL, KPIs)
├── docs/               # Analyst user guide (PDF) and OpenAPI specs
├── reports/            # Generated HTML test reports and charts
└── requirements.txt    # Python dependencies
```
---
🗺️ Roadmap
[ ] Docker / docker-compose setup
[ ] CI pipeline with GitHub Actions
[ ] Migrate from SQLite to PostgreSQL
[ ] Live market price integration
[ ] DCF valuation module
<!-- TODO: edit to reflect your real plans -->
---
🤝 Contributing
Contributions are welcome.
Fork the repository
Create a branch: `git checkout -b feature/your-feature`
Commit your changes and run `pytest`
Open a pull request
---
📜 License
Distributed under the MIT License. See `LICENSE` for details.
---
👤 Author
Siddharth · GitHub
