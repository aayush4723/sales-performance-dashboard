# Automated Data Quality Report

## 1. Ingestion & Volume Summary

| Metric | Value |
| --- | ---: |
| Raw Row Count | 9,994 |
| Clean Row Count | 9,993 |
| Rows Removed | 1 |
| Retention Rate | 99.99% |
| Raw Columns | 21 |
| Enriched Columns | 35 |

## 2. Cleaning & Anomaly Audit

| Check | Rows Affected |
| --- | ---: |
| Invalid / Unparseable Dates | 0 |
| Missing Critical Fields | 0 |
| Exact Duplicate Rows | 1 |
| Duplicate Order-Product Lines | 0 |
| Invalid Quantity (<= 0) | 0 |
| Invalid Sales (<= 0) | 0 |
| Invalid Discount (<0 or >=1) | 0 |
| Ship Date < Order Date | 0 |
| Date Filter Exclusions | 0 |
| Sales Outliers Flagged (IQR > $498.93) | 1,167 |

## 3. Post-Cleaning Integrity Checks

- **Remaining Null Values**: 0 columns with nulls
- **Order Date Coverage**: `2014-01-03` to `2017-12-30`
- **Unique Orders**: 5,009
- **Unique Customers**: 793
- **Unique Products**: 1,862
- **Total Net Revenue**: $2,296,919.49
- **Total Profit**: $286,409.08
