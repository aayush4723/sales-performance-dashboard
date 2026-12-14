-- =============================================================================
-- File: sql/05_reconciliation_checks.sql
-- Purpose: Data Validation & Python-vs-Oracle Reconciliation Queries
-- =============================================================================

-- 1. Table Row Counts (Compare against data_quality_report.json)
SELECT 'DIM_CUSTOMERS' AS table_name, COUNT(*) AS row_count FROM DIM_CUSTOMERS
UNION ALL
SELECT 'DIM_PRODUCTS',  COUNT(*) FROM DIM_PRODUCTS
UNION ALL
SELECT 'DIM_LOCATIONS', COUNT(*) FROM DIM_LOCATIONS
UNION ALL
SELECT 'FACT_SALES',    COUNT(*) FROM FACT_SALES;

-- 2. Referential Integrity / Orphan Check (Must return 0 rows)
SELECT COUNT(*) AS orphan_customer_rows
FROM FACT_SALES f
LEFT JOIN DIM_CUSTOMERS c ON f.customer_id = c.customer_id
WHERE c.customer_id IS NULL;

SELECT COUNT(*) AS orphan_product_rows
FROM FACT_SALES f
LEFT JOIN DIM_PRODUCTS p ON f.product_id = p.product_id
WHERE p.product_id IS NULL;

-- 3. Business Rule Sanity Checks (All counts must equal 0)
SELECT
    SUM(CASE WHEN quantity <= 0 THEN 1 ELSE 0 END) AS bad_quantity_rows,
    SUM(CASE WHEN sales <= 0 THEN 1 ELSE 0 END)    AS bad_sales_rows,
    SUM(CASE WHEN discount < 0 OR discount >= 1 THEN 1 ELSE 0 END) AS bad_discount_rows,
    SUM(CASE WHEN ship_date < order_date THEN 1 ELSE 0 END) AS bad_ship_date_rows
FROM FACT_SALES;

-- 4. Exact KPI Reconciliation Totals (Compare against Python analytics_summary.json)
SELECT
    ROUND(SUM(sales), 2)     AS oracle_total_revenue,
    ROUND(SUM(profit), 2)    AS oracle_total_profit,
    COUNT(DISTINCT order_id) AS oracle_total_orders,
    SUM(quantity)            AS oracle_total_quantity,
    ROUND(SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS oracle_aov
FROM FACT_SALES;
