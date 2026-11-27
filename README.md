# 🏛️ Nifty 100 Financial Analytics & Valuation Terminal

**An end-to-end financial analytics platform for exploring, screening, and analyzing Nifty 100 companies using multi-year financial statement data.**

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/Testing-Pytest-green?logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## 📌 Overview

Analyzing the financial health of multiple companies often involves working with scattered financial statements, spreadsheets, and inconsistent datasets.

The **Nifty 100 Financial Analytics & Valuation Terminal** addresses this by bringing financial data ingestion, analysis, screening, and reporting into a unified platform.

The system processes multi-year financial statements, stores structured data in SQLite, and makes it accessible through an interactive Streamlit dashboard and a FastAPI REST API.

It also incorporates machine learning techniques to identify financial patterns, detect unusual metrics, and explore relationships between financial indicators.

## ✨ Key Features

| Module | Capabilities |
|---|---|
| **ETL Pipeline** | Ingests, cleans, transforms, and stores multi-year financial statements |
| **Financial Database** | Structured SQLite storage with indexed relational tables |
| **Interactive Dashboard** | Company analysis, financial screening, peer comparisons, and capital allocation visualizations |
| **REST API** | FastAPI backend with 16 endpoints and interactive Swagger documentation |
| **Machine Learning** | KMeans clustering, Z-score anomaly detection, and KPI correlation analysis |
| **PDF Reporting** | Automated company tearsheets, sector summaries, and portfolio statistics |

### 📊 Financial Analysis

The platform works with three primary financial datasets:

- Profit & Loss Statements
- Balance Sheets
- Financial Ratios

These datasets provide the foundation for analyzing company performance, financial stability, profitability, and operational efficiency.

## 🏗️ System Architecture

The platform follows a modular architecture that separates data ingestion, storage, application services, analytics, and reporting.

```text
              RAW FINANCIAL DATA
                      |
                      ▼
              ┌───────────────┐
              │   ETL PIPELINE│
              │   src/etl     │
              └───────┬───────┘
                      |
                      ▼
              ┌───────────────┐
              │    SQLite     │
              │   Database    │
              └───────┬───────┘
                      |
          ┌───────────┼───────────┐
          |           |           |
          ▼           ▼           ▼
      ┌────────┐ ┌──────────┐ ┌────────────┐
      │ FastAPI│ │Streamlit │ │ Analytics  │
      │  REST  │ │Dashboard │ │   & ML     │
      │  API   │ │          │ │            │
      └────────┘ └──────────┘ └─────┬──────┘
                                   |
                                   ▼
                            ┌────────────┐
                            │ PDF Reports│
                            └────────────┘
```

## 🧰 Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.11+ |
| Data Processing | Pandas, NumPy |
| Database | SQLite |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| Machine Learning | Scikit-learn, SciPy |
| Visualization | Dashboard charts and analytical visualizations |
| Reporting | ReportLab |
| Testing | Pytest |

## 🤖 Machine Learning & Analytics

The analytics module provides three complementary approaches to understanding financial data.

**1. Financial Clustering — KMeans**

Groups companies into five financial archetypes based on selected financial ratios and indicators.

**2. Anomaly Detection — Z-Score Analysis**

Identifies unusually high or low financial metrics relative to the selected comparison group.

**3. KPI Correlation Analysis — Pearson Correlation**

Examines relationships between financial indicators using Pearson correlation coefficients and correlation matrices.

Analytical outputs and visualizations are saved in the `reports/` directory.

## 🚀 Getting Started

### Prerequisites

- Python 3.11 or newer
- pip
- Git

### 1. Clone the repository

```bash
git clone https://github.com/siddharthh-29/fintech-etl-sprint.git

cd fintech-etl-sprint
```

### 2. Create a virtual environment

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS**

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Build the database

Run the ETL pipeline:

```bash
python -m src.etl.main
```

This step processes the financial datasets and populates the SQLite database.

> Ensure the required raw financial datasets are available before running the pipeline.

## 🖥️ Running the Application

### Start the FastAPI Backend

```bash
uvicorn src.api.main:app --reload
```

API documentation:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### Launch the Streamlit Dashboard

```bash
streamlit run src/dashboard/app.py
```

Access the dashboard at:

`http://localhost:8501`

### Generate PDF Reports

```bash
python -m src.reports.generate_reports
```

Generated reports are stored in the `reports/` directory.

> Verify the module paths against the current repository structure before using these commands.

## 🔌 API Reference

The FastAPI backend exposes 16 REST endpoints for accessing financial data and analytical results.

Interactive documentation is available through Swagger UI at `/docs`.

| Resource | Purpose |
|---|---|
| Companies | Access company-level information |
| Financial Statements | Retrieve historical financial statement data |
| Financial Ratios | Access company financial metrics |
| Analytics | Retrieve analytical results |
| Screening | Filter companies based on financial criteria |

*Detailed endpoint paths and request/response schemas are documented in the OpenAPI specification.*

## 🧪 Testing

The project uses Pytest for automated testing.

Run the test suite:

```bash
pytest tests/ -v
```

Test coverage includes:

- API functionality
- ETL pipeline operations
- Financial KPI calculations

## 📂 Project Structure

```text
fintech-etl-sprint/
│
├── src/
│   ├── api/              # FastAPI application and routes
│   ├── analytics/        # ML models and financial analytics
│   ├── dashboard/        # Streamlit dashboard
│   ├── etl/              # Data ingestion and transformation
│   └── reports/          # PDF report generation
│
├── tests/                # Automated test suites
├── docs/                 # Documentation and OpenAPI specifications
├── reports/              # Generated reports and visualizations
├── requirements.txt      # Project dependencies
└── README.md
```

## 🗺️ Future Improvements

- [ ] Docker and Docker Compose support
- [ ] Continuous Integration with GitHub Actions
- [ ] PostgreSQL database migration
- [ ] Live market price integration
- [ ] Discounted Cash Flow (DCF) valuation module

## 🤝 Contributing

Contributions, suggestions, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Run the test suite.
5. Submit a pull request.

## 📜 License

This project is licensed under the [MIT License](LICENSE).

## 👨‍💻 Author

**Siddharth**

[GitHub Profile](https://github.com/siddharthh-29)

---

*Disclaimer: This project is intended for educational and analytical purposes only. It does not constitute financial or investment advice.*
