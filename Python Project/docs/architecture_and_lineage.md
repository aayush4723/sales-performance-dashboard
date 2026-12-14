# System Architecture & Data Lineage

## End-to-End Pipeline Architecture

```mermaid
flowchart LR
    A["Raw CSV<br/>(data/raw/retail_sales_raw.csv)"] --> B["Ingestion & Profiling<br/>(src/ingestion/loader.py)"]
    B --> C["Cleaning & Validation<br/>(src/cleaning/cleaner.py)"]
    C --> D["Feature Engineering<br/>(src/cleaning/features.py)"]
    D --> E["Star Schema Builder<br/>(src/database/schema_builder.py)"]
    E --> F["Processed CSVs<br/>(data/processed/*.csv)"]
    E --> G["Oracle DB Loader<br/>(src/database/oracle_loader.py)"]
    E --> H["SQLite SQL Verifier<br/>(src/database/sqlite_verifier.py)"]
    F --> I["Power BI Desktop<br/>(powerbi/*.dax, *.pq)"]
    D --> J["Analytics & Charts<br/>(src/analytics/*.py)"]
    J --> K["Business Report & DQ Audit<br/>(reports/*.md, figures/*.png)"]
```

## Data Lineage & Transformation Rules
1. **Raw Layer (`data/raw/`)**: Immutable source CSV. Never modified in place.
2. **Validation & Cleaning**:
   - Column normalization to `snake_case`.
   - Date parsing (`order_date`, `ship_date`) and enforcement of `ship_date >= order_date`.
   - Removal of missing critical keys, exact duplicates, and business-rule violations (`quantity <= 0`, `sales <= 0`, `discount < 0` or `>= 1`).
   - IQR outlier flagging (`is_sales_outlier`) without deleting legitimate high-value orders.
3. **Enrichment Layer**:
   - Derived `gross_sales`, `unit_price`, `discount_amount`, `profit_margin_pct`, `shipping_days`, and calendar attributes.
4. **Serving Layer**:
   - Normalized into 1 Fact table (`FACT_SALES`) and 3 Dimension tables (`DIM_CUSTOMERS`, `DIM_PRODUCTS`, `DIM_LOCATIONS`) for both Oracle Database and Power BI Star Schema.
   - Reconciled automatically via SQL queries against Python Pandas totals.
