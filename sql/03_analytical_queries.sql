-- =============================================================================
-- File: sql/03_analytical_queries.sql
-- Purpose: Business Intelligence & Analytical SQL Queries (Oracle SQL)
-- =============================================================================

-- 1. Executive KPIs: Total Revenue, Profit, Total Orders, Quantity, Average Order Value
SELECT
    ROUND(SUM(sales), 2)                                     AS total_revenue,
    ROUND(SUM(profit), 2)                                    AS total_profit,
    ROUND((SUM(profit) / NULLIF(SUM(sales), 0)) * 100, 2)    AS profit_margin_pct,
    COUNT(DISTINCT order_id)                                 AS total_orders,
    SUM(quantity)                                            AS total_quantity,
    ROUND(SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS avg_order_value
FROM FACT_SALES;

-- 2. Monthly Revenue Trend & Month-over-Month (MoM) Growth % (CTE + LAG)
WITH monthly_agg AS (
    SELECT
        order_year,
        order_month,
        order_year_month,
        ROUND(SUM(sales), 2)     AS monthly_revenue,
        ROUND(SUM(profit), 2)    AS monthly_profit,
        COUNT(DISTINCT order_id) AS monthly_orders
    FROM FACT_SALES
    GROUP BY order_year, order_month, order_year_month
)
SELECT
    order_year_month,
    monthly_revenue,
    monthly_profit,
    monthly_orders,
    LAG(monthly_revenue) OVER (ORDER BY order_year, order_month) AS prev_month_revenue,
    ROUND(
        (monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY order_year, order_month))
        / NULLIF(LAG(monthly_revenue) OVER (ORDER BY order_year, order_month), 0) * 100,
        2
    ) AS mom_growth_pct
FROM monthly_agg
ORDER BY order_year, order_month;

-- 3. Quarterly Revenue & Year-over-Year (YoY) Comparison (CTE + Partitioned LAG)
WITH quarterly_agg AS (
    SELECT
        order_year,
        order_quarter,
        ROUND(SUM(sales), 2)  AS quarterly_revenue,
        ROUND(SUM(profit), 2) AS quarterly_profit,
        COUNT(DISTINCT order_id) AS total_orders
    FROM FACT_SALES
    GROUP BY order_year, order_quarter
)
SELECT
    order_year,
    order_quarter,
    quarterly_revenue,
    quarterly_profit,
    LAG(quarterly_revenue) OVER (PARTITION BY order_quarter ORDER BY order_year) AS prev_year_qtr_rev,
    ROUND(
        (quarterly_revenue - LAG(quarterly_revenue) OVER (PARTITION BY order_quarter ORDER BY order_year))
        / NULLIF(LAG(quarterly_revenue) OVER (PARTITION BY order_quarter ORDER BY order_year), 0) * 100,
        2
    ) AS yoy_growth_pct
FROM quarterly_agg
ORDER BY order_year, order_quarter;

-- 4. Regional Sales Rankings & Revenue Share (Window RANK & Ratio)
WITH regional_sales AS (
    SELECT
        l.region,
        ROUND(SUM(f.sales), 2)      AS total_revenue,
        ROUND(SUM(f.profit), 2)     AS total_profit,
        COUNT(DISTINCT f.order_id)  AS total_orders,
        COUNT(DISTINCT f.customer_id) AS unique_customers
    FROM FACT_SALES f
    JOIN DIM_LOCATIONS l ON f.location_id = l.location_id
    GROUP BY l.region
)
SELECT
    RANK() OVER (ORDER BY total_revenue DESC) AS revenue_rank,
    region,
    total_revenue,
    total_profit,
    ROUND((total_profit / NULLIF(total_revenue, 0)) * 100, 2) AS profit_margin_pct,
    ROUND((total_revenue / SUM(total_revenue) OVER ()) * 100, 2) AS revenue_share_pct,
    total_orders,
    unique_customers
FROM regional_sales
ORDER BY revenue_rank;

-- 5. Top 15 Cities by Revenue (Join + Window Ranking)
SELECT *
FROM (
    SELECT
        l.city,
        l.state,
        l.region,
        ROUND(SUM(f.sales), 2)  AS city_revenue,
        ROUND(SUM(f.profit), 2) AS city_profit,
        COUNT(DISTINCT f.order_id) AS total_orders,
        DENSE_RANK() OVER (ORDER BY SUM(f.sales) DESC) AS city_rank
    FROM FACT_SALES f
    JOIN DIM_LOCATIONS l ON f.location_id = l.location_id
    GROUP BY l.city, l.state, l.region
)
WHERE city_rank <= 15
ORDER BY city_rank;

-- 6. Category & Loss-Making Sub-Category Analysis (GROUP BY + HAVING)
SELECT
    p.category,
    p.sub_category,
    ROUND(SUM(f.sales), 2)  AS total_revenue,
    ROUND(SUM(f.profit), 2) AS total_profit,
    ROUND(AVG(f.discount) * 100, 2) AS avg_discount_pct,
    ROUND((SUM(f.profit) / NULLIF(SUM(f.sales), 0)) * 100, 2) AS profit_margin_pct
FROM FACT_SALES f
JOIN DIM_PRODUCTS p ON f.product_id = p.product_id
GROUP BY p.category, p.sub_category
HAVING SUM(f.profit) < 0
ORDER BY total_profit ASC;

-- 7. Top 10 Products by Revenue (CTE + DENSE_RANK)
WITH product_totals AS (
    SELECT
        p.product_id,
        p.product_name,
        p.category,
        p.sub_category,
        ROUND(SUM(f.sales), 2)  AS product_revenue,
        ROUND(SUM(f.profit), 2) AS product_profit,
        SUM(f.quantity)         AS units_sold,
        DENSE_RANK() OVER (ORDER BY SUM(f.sales) DESC) AS product_rank
    FROM FACT_SALES f
    JOIN DIM_PRODUCTS p ON f.product_id = p.product_id
    GROUP BY p.product_id, p.product_name, p.category, p.sub_category
)
SELECT *
FROM product_totals
WHERE product_rank <= 10
ORDER BY product_rank;

-- 8. Declining Products (Latest Year vs Prior Year using CASE + Subquery)
WITH yr_bounds AS (
    SELECT MAX(order_year) AS curr_yr, MAX(order_year) - 1 AS prev_yr
    FROM FACT_SALES
),
prod_yoy AS (
    SELECT
        p.product_id,
        p.product_name,
        p.category,
        ROUND(SUM(CASE WHEN f.order_year = y.prev_yr THEN f.sales ELSE 0 END), 2) AS prev_yr_sales,
        ROUND(SUM(CASE WHEN f.order_year = y.curr_yr THEN f.sales ELSE 0 END), 2) AS curr_yr_sales
    FROM FACT_SALES f
    JOIN DIM_PRODUCTS p ON f.product_id = p.product_id
    CROSS JOIN yr_bounds y
    WHERE f.order_year IN (y.prev_yr, y.curr_yr)
    GROUP BY p.product_id, p.product_name, p.category
    HAVING SUM(CASE WHEN f.order_year = y.prev_yr THEN f.sales ELSE 0 END) >= 500
)
SELECT
    product_id,
    product_name,
    category,
    prev_yr_sales,
    curr_yr_sales,
    ROUND(curr_yr_sales - prev_yr_sales, 2) AS revenue_change
FROM prod_yoy
WHERE curr_yr_sales < prev_yr_sales
ORDER BY revenue_change ASC
FETCH FIRST 10 ROWS ONLY;

-- 9. Top 10 Customers & Cumulative Pareto Revenue Share (Window SUM OVER)
WITH cust_totals AS (
    SELECT
        c.customer_id,
        c.customer_name,
        c.segment,
        ROUND(SUM(f.sales), 2)  AS customer_revenue,
        ROUND(SUM(f.profit), 2) AS customer_profit,
        COUNT(DISTINCT f.order_id) AS total_orders
    FROM FACT_SALES f
    JOIN DIM_CUSTOMERS c ON f.customer_id = c.customer_id
    GROUP BY c.customer_id, c.customer_name, c.segment
),
cust_pareto AS (
    SELECT
        customer_id,
        customer_name,
        segment,
        customer_revenue,
        customer_profit,
        total_orders,
        ROUND((customer_revenue / SUM(customer_revenue) OVER ()) * 100, 2) AS revenue_share_pct,
        ROUND(
            (SUM(customer_revenue) OVER (ORDER BY customer_revenue DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
            / SUM(customer_revenue) OVER ()) * 100,
            2
        ) AS cumulative_share_pct,
        RANK() OVER (ORDER BY customer_revenue DESC) AS cust_rank
    FROM cust_totals
)
SELECT *
FROM cust_pareto
WHERE cust_rank <= 10
ORDER BY cust_rank;

-- 10. Discount Band Impact on Profitability (CASE Bucketing)
SELECT
    CASE
        WHEN discount = 0 THEN '0% (No Discount)'
        WHEN discount <= 0.15 THEN '1% - 15%'
        WHEN discount <= 0.30 THEN '16% - 30%'
        WHEN discount <= 0.50 THEN '31% - 50%'
        ELSE '> 50%'
    END AS discount_band,
    COUNT(*)                  AS line_items,
    ROUND(SUM(sales), 2)      AS total_revenue,
    ROUND(SUM(profit), 2)     AS total_profit,
    ROUND(AVG(profit_margin_pct), 2) AS avg_margin_pct
FROM FACT_SALES
GROUP BY
    CASE
        WHEN discount = 0 THEN '0% (No Discount)'
        WHEN discount <= 0.15 THEN '1% - 15%'
        WHEN discount <= 0.30 THEN '16% - 30%'
        WHEN discount <= 0.50 THEN '31% - 50%'
        ELSE '> 50%'
    END
ORDER BY avg_margin_pct DESC;
