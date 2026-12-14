-- =============================================================================
-- File: sql/04_views_and_plsql.sql
-- Purpose: Analytical Views, PL/SQL Function, and PL/SQL Stored Procedures
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. Analytical Views (Power BI / Reporting Layer)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW VW_EXECUTIVE_KPI_SUMMARY AS
SELECT
    ROUND(SUM(sales), 2)                                     AS total_revenue,
    ROUND(SUM(profit), 2)                                    AS total_profit,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2)    AS profit_margin_pct,
    COUNT(DISTINCT order_id)                                 AS total_orders,
    SUM(quantity)                                            AS total_quantity,
    ROUND(SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS avg_order_value
FROM FACT_SALES;

CREATE OR REPLACE VIEW VW_MONTHLY_SALES_TREND AS
SELECT
    order_year,
    order_month,
    order_year_month,
    ROUND(SUM(sales), 2)     AS revenue,
    ROUND(SUM(profit), 2)    AS profit,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity)            AS quantity
FROM FACT_SALES
GROUP BY order_year, order_month, order_year_month;

CREATE OR REPLACE VIEW VW_REGIONAL_SCORECARD AS
SELECT
    l.region,
    ROUND(SUM(f.sales), 2)       AS revenue,
    ROUND(SUM(f.profit), 2)      AS profit,
    ROUND((SUM(f.profit) / NULLIF(SUM(f.sales), 0)) * 100, 2) AS profit_margin_pct,
    COUNT(DISTINCT f.order_id)   AS orders,
    COUNT(DISTINCT f.customer_id) AS customers
FROM FACT_SALES f
JOIN DIM_LOCATIONS l ON f.location_id = l.location_id
GROUP BY l.region;

-- -----------------------------------------------------------------------------
-- 2. PL/SQL Function: Customer Lifetime Value (Total Net Revenue)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION FN_GET_CUSTOMER_LIFETIME_VALUE (
    p_customer_id IN DIM_CUSTOMERS.customer_id%TYPE
) RETURN NUMBER IS
    v_total_revenue NUMBER(14,2) := 0;
BEGIN
    SELECT NVL(ROUND(SUM(sales), 2), 0)
    INTO v_total_revenue
    FROM FACT_SALES
    WHERE customer_id = p_customer_id;

    RETURN v_total_revenue;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RETURN 0;
END FN_GET_CUSTOMER_LIFETIME_VALUE;
/

-- -----------------------------------------------------------------------------
-- 3. PL/SQL Procedure: Regional Performance Summary for Configurable Date Range
-- -----------------------------------------------------------------------------
CREATE OR REPLACE PROCEDURE SP_GET_REGION_PERFORMANCE (
    p_region       IN  DIM_LOCATIONS.region%TYPE,
    p_start_date   IN  DATE,
    p_end_date     IN  DATE,
    p_total_sales  OUT NUMBER,
    p_total_profit OUT NUMBER,
    p_order_count  OUT NUMBER
) IS
BEGIN
    IF p_start_date > p_end_date THEN
        RAISE_APPLICATION_ERROR(-20001, 'Start date must not exceed end date.');
    END IF;

    SELECT
        NVL(ROUND(SUM(f.sales), 2), 0),
        NVL(ROUND(SUM(f.profit), 2), 0),
        COUNT(DISTINCT f.order_id)
    INTO
        p_total_sales,
        p_total_profit,
        p_order_count
    FROM FACT_SALES f
    JOIN DIM_LOCATIONS l ON f.location_id = l.location_id
    WHERE UPPER(l.region) = UPPER(p_region)
      AND f.order_date BETWEEN p_start_date AND p_end_date;
END SP_GET_REGION_PERFORMANCE;
/

-- -----------------------------------------------------------------------------
-- 4. PL/SQL Procedure: Audit High-Discount Loss-Making Orders
-- -----------------------------------------------------------------------------
CREATE OR REPLACE PROCEDURE SP_AUDIT_LOSS_MAKING_ORDERS (
    p_min_discount IN NUMBER DEFAULT 0.30
) IS
    v_count NUMBER := 0;
    v_loss  NUMBER(14,2) := 0;
BEGIN
    SELECT COUNT(*), NVL(ROUND(SUM(profit), 2), 0)
    INTO v_count, v_loss
    FROM FACT_SALES
    WHERE discount >= p_min_discount
      AND profit < 0;

    DBMS_OUTPUT.PUT_LINE(
        'Audit Summary (Discount >= ' || (p_min_discount * 100) || '%): ' ||
        v_count || ' loss-making line items totaling $' || v_loss || ' in losses.'
    );
END SP_AUDIT_LOSS_MAKING_ORDERS;
/
