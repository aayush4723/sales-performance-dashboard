-- =============================================================================
-- File: sql/02_bulk_load_instructions.sql
-- Purpose: Sample inserts and bulk loading instructions for Oracle Database
-- =============================================================================

-- OPTION A (Recommended): Automated Python Bulk Load via python-oracledb
-- Run from project root after configuring .env:
--   python -m src.main --load-oracle

-- OPTION B: Oracle SQL*Loader (sqlldr) using CSVs in data/processed/
--   sqlldr userid=sales_analytics/password@localhost:1521/XEPDB1 control=sql/fact_sales.ctl

-- OPTION C: Sample Manual Inserts (for quick smoke testing)
INSERT INTO DIM_CUSTOMERS (customer_id, customer_name, segment)
VALUES ('CG-12520', 'Claire Gute', 'Consumer');

INSERT INTO DIM_PRODUCTS (product_id, product_name, category, sub_category)
VALUES ('FUR-BO-10001798', 'Bush Somerset Collection Bookcase', 'Furniture', 'Bookcases');

INSERT INTO DIM_LOCATIONS (location_id, country, region, state, city, postal_code)
VALUES (1, 'United States', 'South', 'Kentucky', 'Henderson', '42420');

INSERT INTO FACT_SALES (
    line_id, order_id, order_date, ship_date, ship_mode,
    customer_id, product_id, location_id,
    quantity, unit_price, gross_sales, discount, discount_amount,
    sales, profit, profit_margin_pct, shipping_days,
    order_year, order_quarter, order_month, order_year_month,
    is_profitable, is_sales_outlier
) VALUES (
    1, 'CA-2016-152156', DATE '2016-11-08', DATE '2016-11-11', 'Second Class',
    'CG-12520', 'FUR-BO-10001798', 1,
    2, 130.98, 261.96, 0, 0,
    261.96, 41.9136, 16.00, 3,
    2016, 4, 11, '2016-11',
    1, 0
);

COMMIT;
