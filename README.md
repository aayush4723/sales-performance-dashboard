# Sales Performance Dashboard — Retail & E-Commerce Analytics

An end-to-end, industry-grade retail analytics project built with **Python (Pandas, NumPy, Matplotlib, Seaborn)**, **Oracle SQL & PL/SQL**, **SQLite Reconciliation**, **Power BI (DAX & Power Query)**, and **Streamlit**.

- **Live Streamlit App**: https://sales-performance-dashboard-nn8h6zblejcggep5fafggk.streamlit.app/
- **Project Demo Video**: https://drive.google.com/file/d/1XJGoou8XvsNVGicrhgpUzEuLceNN6OPk/view?usp=sharing
- **Final Report**: [Aayush_Sharma_HCL_Data_Analyst_Sales_Performance_Report.docx](Aayush_Sharma_HCL_Data_Analyst_Sales_Performance_Report.docx)

---

## 1. Business Problem & Objectives
Management needs a unified analytics solution to evaluate retail performance across regions, categories, products, and customer segments, answering:
- Which products and categories generate the most revenue and profit?
- Which regions and cities perform best, and where are margins lagging?
- What are the monthly and quarterly (YoY) sales trends?
- Which products are declining year-over-year?
- What is the Average Order Value (AOV) and customer segment contribution?
- How do discounting practices impact profitability, and what actions should management take?

---

## 2. Key Results (Verified)
- **Net Revenue**: `\$2,296,919.49` across `5,009` distinct orders (`9,993` validated line items)
- **Total Profit**: `\$286,409.08` (**12.47%** profit margin) | **AOV**: `\$458.56`
- **Top Region**: **West** (`\$725,457.82`, 31.58% share, 14.94% margin); **Central** lags at **7.92%** margin.
- **Top Category**: **Technology** (`\$836,154.03`, 17.40% margin). **Furniture** (`\$741,718.42`) yields only **2.49%** margin due to heavy discounting on **Tables** (`-\$17,725.48` loss) and **Bookcases** (`-\$3,472.56` loss).
- **100% Python-to-SQL Reconciliation**: Automated `pytest` suite (12/12 tests passing) verifies exact parity between Pandas and relational SQL totals.

---

## 3. Architecture & Tech Stack

```
Raw CSV (Superstore) ──► Python Ingestion & Profiling ──► Cleaning & Feature Engineering
                                                                   │
        ┌──────────────────────────────────────────────────────────┴──────────────────────────┐
        ▼                                                                                     ▼
Processed Star Schema CSVs                                                          Python Analytics & Charts
(fact_sales, dim_customers, dim_products, dim_locations)                            (KPIs, Trends, PNG Figures)
        │                                    │
        ▼                                    ▼
Oracle DB (DDL, SQL, PL/SQL)        Power BI Desktop
& Local SQLite Verifier             (DAX + Power Query M)
```

- **Python 3.12**: `pandas`, `numpy`, `matplotlib`, `seaborn`, `oracledb`, `python-dotenv`, `pytest`, `jupyter`
- **Database**: Oracle SQL (DDL, PK/FK constraints, indexes, CTEs, window functions), PL/SQL (stored procedures & functions), SQLite local verification mirror
- **BI**: Power BI Star Schema, DAX measures (`powerbi/dax_measures.dax`), Power Query M (`powerbi/power_query_m_scripts.pq`)

---

## 4. Repository Structure

```text
sales-performance-dashboard/
├── data/
│   ├── raw/                  # Immutable raw Superstore CSV
│   └── processed/            # Cleaned flat CSV, normalized star-schema CSVs, SQLite mirror
├── docs/
│   ├── architecture_and_lineage.md
│   ├── data_dictionary.md
│   ├── kpi_definitions.md
│   └── test_cases_report.md
├── notebooks/
│   └── 01_eda_sales_performance.ipynb
├── powerbi/
│   ├── dax_measures.dax
│   ├── power_query_m_scripts.pq
│   └── dashboard_specification.md
├── reports/
│   ├── figures/              # Generated Matplotlib/Seaborn charts
│   ├── tables/               # Exported analytical summary CSVs
│   ├── analytics_summary.json
│   ├── business_insights_report.md
│   └── data_quality_report.md
├── sql/
│   ├── 01_ddl_schema.sql
│   ├── 02_bulk_load_instructions.sql
│   ├── 03_analytical_queries.sql
│   ├── 04_views_and_plsql.sql
│   └── 05_reconciliation_checks.sql
├── src/
│   ├── analytics/            # KPI calculations & visualizations
│   ├── cleaning/             # Cleaning, feature engineering, DQ reporting
│   ├── database/             # Star-schema builder, Oracle loader, SQLite verifier
│   ├── ingestion/            # CSV loader & profiler
│   ├── utils/                # Config & logging
│   └── main.py               # End-to-end ETL CLI entrypoint
├── tests/
│   └── test_pipeline.py      # 12 automated unit & reconciliation tests
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 5. Setup & Execution

### 5.1 Environment Setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

### 5.2 Run the End-to-End Python ETL Pipeline
```powershell
python -m src.main
```
Optional configurable date range:
```powershell
python -m src.main --start-date 2016-01-01 --end-date 2017-12-31
```

### 5.3 Run Automated Tests & Reconciliation
```powershell
pytest -v
```

### 5.4 Oracle Database Setup (Requires Oracle 19c/21c/23ai XE or Free)
1. Execute `sql/01_ddl_schema.sql` in SQL*Plus or SQL Developer to create `DIM_CUSTOMERS`, `DIM_PRODUCTS`, `DIM_LOCATIONS`, `FACT_SALES`, and indexes.
2. Configure `ORACLE_USER`, `ORACLE_PASSWORD`, and `ORACLE_DSN` in `.env`.
3. Run `python -m src.main --load-oracle` (or use `sql/02_bulk_load_instructions.sql`).
4. Run `sql/03_analytical_queries.sql`, `sql/04_views_and_plsql.sql`, and `sql/05_reconciliation_checks.sql`.

### 5.5 Power BI Dashboard Setup (Requires Power BI Desktop)
Follow the step-by-step instructions in [powerbi/dashboard_specification.md](powerbi/dashboard_specification.md) using `data/processed/*.csv`, `powerbi/power_query_m_scripts.pq`, and `powerbi/dax_measures.dax`.

### 5.6 Interactive Streamlit Web App & Cloud Deployment
Run locally:
```powershell
streamlit run app.py
```
Deploy free on **Streamlit Community Cloud**:
1. Push this repository to GitHub (`git add . && git commit -m "Complete project with Streamlit app" && git push`).
2. Go to [share.streamlit.io](https://share.streamlit.io/), click **New app**, select your repo, branch `main`, and main file path `app.py`.
3. Click **Deploy!** — Streamlit Cloud will automatically install `requirements.txt` and host your live dashboard URL.

---

## 6. Visual Outputs & Power BI Screenshots

### Python Charts (`reports/figures/`)
- `01_monthly_revenue_profit_trend.png` — Monthly Net Revenue vs. Profit
- `02_regional_performance.png` — Net Revenue & Share by Region
- `03_category_subcategory_performance.png` — Category Revenue & Sub-Category Profit/Loss
- `04_top10_products.png` — Top 10 Products by Net Revenue
- `05_discount_vs_profit_margin.png` — Discount Band Impact on Mean Profit Margin
- `06_customer_segment_contribution.png` — Revenue Share by Customer Segment

### Power BI Dashboard (`power bi/Sales_Performance_Dashboard.pbix` & `screenshots/`)
- `01_data_model.png` — 4-Table Star Schema + `Dim_Date` Relationships
- `02_executive_overview.png` — Executive Overview (KPIs, Trends, Region, Category, Top 10 Products)
- `03_filtered_overview.png` — Interactive Slicer Filtering
- `04_regional_category.png` — Regional Map & Sub-Category Profit/Loss Deep Dive
- `05_customer_trends.png` — Customer Segments, Top Customers & Monthly Comparison

---

## 7. Limitations & Future Scope
- **Environment Notes**: Oracle SQL/PL/SQL scripts are verified via the local SQLite mirror and automated tests; live Oracle execution requires a local Oracle Database installation. The Power BI Desktop `.pbix` and 5 screenshots are included in `power bi/` and `screenshots/`.
- **Future Scope**: Automated Airflow/cron orchestration, RFM customer churn scoring, and Q4 demand forecasting.
