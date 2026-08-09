\# 🏛️ Nifty 100 Financial Analytics \& Valuation Terminal



\[!\[Python Version](https://img.shields.io/badge/python-3.11%252B-blue.svg)](https://www.python.org/)

\[!\[FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-teal.svg)](https://fastapi.tiangolo.com/)

\[!\[Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-red.svg)](https://streamlit.io/)

\[!\[License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)



An institutional-grade quantitative finance platform designed for comprehensive fundamental screening, machine learning cluster analysis, automated PDF equity research generation, and high-performance REST API services for Nifty 100 equities.



\---



\## 🚀 Key Features



\* \*\*Data Engineering \& ETL Pipeline:\*\* Automated ingestion, cleaning, normalization, and relational storage of multi-year financial statements (`profit\_and\_loss`, `balance\_sheet`, `financial\_ratios`) with SQLite backend indexing.

\* \*\*Streamlit Interactive Workspace:\*\* Multi-page institutional dashboard featuring executive summaries, deep company profiles, dynamic screener presets, peer benchmarking, and capital allocation maps.

\* \*\*FastAPI Backend:\*\* 16 robust REST endpoints complete with OpenAPI/Swagger interactive documentation (`/docs`), CORS support, and robust error handling.

\* \*\*Machine Learning Analytics:\*\* Unsupervised KMeans clustering (categorizing companies into 5 financial archetypes), anomaly/outlier Z-scoring, and Pearson KPI correlation matrices.

\* \*\*Automated PDF Equity Reports:\*\* Batch generation of professional ReportLab research tearsheets, sector performance summaries, and portfolio stats.

\* \*\*Rigorous Test Suite:\*\* 100+ automated `pytest` unit and API integration tests with HTML reports.



\---



\## 📂 Project Architecture



```text

FinTech Project/

│

├── src/

│   ├── api/                 # FastAPI backend app \& routes

│   ├── analytics/           # ML clustering, load testing, KPI models

│   ├── dashboard/           # Streamlit multi-page interface (Home, Profile, Screener, etc.)

│   ├── etl/                 # Data pipelines, ingestion, and loaders

│   └── reports/             # ReportLab PDF tearsheet and guide generators

│

├── tests/                   # Pytest test suites (API, ETL, KPIs)

├── docs/                    # Institutional Analyst User Guide (PDF) \& OpenAPI specs

├── reports/                 # Generated HTML test reports \& analysis charts

└── requirements.txt         # Project Python dependencies

