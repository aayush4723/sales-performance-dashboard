# Changelog — `Aayush_Sharma_HCL_Data_Analyst_Sales_Performance_Report.docx`

## 1. Corrections & Technical Consistency Fixes
- **Fixed Power BI Documentation Paths**: Corrected references from `powerbi/` to the actual repository locations `documentation/` (`dax_measures.dax`, `power_query_m_scripts.pq`, `dashboard_specification.md`) and `power bi/Sales_Performance_Dashboard.pbix`.
- **Corrected DAX Measure Count**: Updated measure count from `14` to the exact count of **16 DAX measures** present in `documentation/dax_measures.dax`.
- **Clarified Dashboard Page Counts**: Distinguished between the **3 report pages implemented in `power bi/Sales_Performance_Dashboard.pbix`** (evidenced in `screenshots/02`–`05`) and the **5-page reference blueprint** in `documentation/dashboard_specification.md`.
- **Added Streamlit Web Application**: Documented `app.py` (interactive Streamlit + Plotly dashboard) and its `streamlit.testing.v1.AppTest` verification.
- **Added Missing Analytical Tables**: Included the **Top 5 Declining Products (YoY)**, **Loss-Making Sub-Categories**, and **Top 5 Customers (Pareto)** tables in Section 6.
- **Explicit Oracle Verification Note**: Clarified that Oracle SQL/PL/SQL scripts were authored for Oracle 19c/21c/23ai while runtime SQL reconciliation was executed against `data/processed/retail_sales_mirror.sqlite`.

## 2. Presentation & Layout Enhancements
- Added a dedicated **Cover Page** with **HCLTech Career Shaper – Data Analyst Track** branding, candidate details (**Aayush Sharma**), project title, domain, GitHub link (`https://github.com/aayush4723/sales-performance-dashboard.git`), live Streamlit link (`https://sales-performance-dashboard-nn8h6zblejcggep5fafggk.streamlit.app/`), and Google Drive demo video link (`https://drive.google.com/file/d/1XJGoou8XvsNVGicrhgpUzEuLceNN6OPk/view?usp=sharing`).
- Enabled `different_first_page_header_footer` with a running header and **`Page X of Y`** page numbering on content pages.
- Applied `keep_with_next` on headings and figure captions to prevent orphaned headings/captions, and embedded all **11 figures** (6 Matplotlib/Seaborn charts + 5 Power BI screenshots).
- Preserved all original source code, datasets, and `reports/Sales_Performance_Dashboard_Final_Report.docx` untouched.

## 3. Items Requiring Manual Verification
1. **Visual Inspection in Microsoft Word / LibreOffice**: Open `Aayush_Sharma_HCL_Data_Analyst_Sales_Performance_Report.docx` to verify page breaks, table column wrapping, and image sizing on your local Word installation.
2. **Oracle Live Execution**: Run `sql/01_ddl_schema.sql` through `sql/05_reconciliation_checks.sql` if submitting with a live Oracle XE/Free instance.
3. **Jupyter Notebook Outputs**: `notebooks/01_eda_sales_performance.ipynb` was not executed with saved cell outputs in the sandbox; run it locally in Jupyter/VS Code if inline notebook outputs are needed.
