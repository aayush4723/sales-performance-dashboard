# Testing & Validation Report

All automated tests are implemented in [test_pipeline.py](file:///C:/Users/aayus/Downloads/Python%20Project/tests/test_pipeline.py) and executed via `pytest -v`.

## Test Case Matrix (12 Cases)

| ID | Test Case | Input / Edge Condition | Expected Outcome | Actual Outcome | Status |
| --- | --- | --- | --- | --- | --- |
| **TC-01** | Missing Raw File | Non-existent CSV path | Raise `DataIngestionError` | Raised `DataIngestionError` | PASSED |
| **TC-02** | Missing Required Columns | CSV with only `Order ID, Sales` | Raise `DataIngestionError` | Raised `DataIngestionError` | PASSED |
| **TC-03** | Missing Critical Fields | Row with `Customer ID = None` | Drop invalid row; `audit['dropped_missing_critical'] == 1` | 1 row dropped, 2 retained | PASSED |
| **TC-04** | Exact Duplicate Removal | Identical transaction with different `Row ID` | Deduplicate; `audit['dropped_exact_duplicates'] == 1` | 1 duplicate removed | PASSED |
| **TC-05** | Invalid Dates & Ship < Order | `"not-a-date"` and `ship_date < order_date` | Both invalid rows rejected | `dropped_invalid_dates=1`, `dropped_invalid_ship_date=1` | PASSED |
| **TC-06** | Negative Sales & Zero Quantity | `Sales = -50.0`, `Quantity = 0` | Both invalid rows rejected | `dropped_invalid_sales=1`, `dropped_invalid_quantity=1` | PASSED |
| **TC-07** | Out-of-Range Discount | `Discount = 1.0` (100%) | Row rejected | `dropped_invalid_discount=1` | PASSED |
| **TC-08** | IQR Outlier Flagging | 10 normal rows + 1 `$10,000` order | Retain all 11 rows; flag outlier as `True` | 11 rows retained, `is_sales_outlier == True` | PASSED |
| **TC-09** | Configurable Date Range | `start_date="2024-02-01"`, `end_date="2024-02-28"` | Retain only February order | 1 row retained, 1 excluded | PASSED |
| **TC-10** | Feature Engineering Math | `Sales=800`, `Discount=0.2`, `Qty=2` | `gross_sales=1000`, `unit_price=500`, `margin=20%`, `shipping_days=3` | Exact match within `1e-4` | PASSED |
| **TC-11** | Executive KPI Accuracy | 2 synthetic orders (`$800` + `$200`) | `Total Revenue=$1,000`, `Orders=2`, `AOV=$500`, `Qty=3` | Exact match | PASSED |
| **TC-12** | End-to-End Python vs SQL Reconciliation | Full Superstore dataset (9,993 clean rows) | SQLite normalized tables match Python KPIs within `$0.01` | Exact match (`$2,296,919.49`, `5,009` orders, `$458.56` AOV) | PASSED |

## Reconciliation Summary (Python vs SQL)

| Metric | Python (`analytics_summary.json`) | SQL (`retail_sales_mirror.sqlite`) | Difference |
| --- | ---: | ---: | ---: |
| Clean Fact Rows | 9,993 | 9,993 | 0 |
| Total Net Revenue | \$2,296,919.49 | \$2,296,919.49 | \$0.00 |
| Total Profit | \$286,409.08 | \$286,409.08 | \$0.00 |
| Total Distinct Orders | 5,009 | 5,009 | 0 |
| Total Units Sold | 37,871 | 37,871 | 0 |
| Average Order Value | \$458.56 | \$458.56 | \$0.00 |
| Top Region | West (\$725,457.82) | West (\$725,457.82) | \$0.00 |

> [!NOTE]
> Oracle SQL & PL/SQL scripts in `sql/` use identical relational logic and formulas, but were not executed against a live Oracle instance because Oracle Database is not installed in this environment.
