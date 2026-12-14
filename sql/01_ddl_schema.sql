-- =============================================================================
-- File: sql/01_ddl_schema.sql
-- Purpose: Normalized Star / 3NF Schema for Retail Sales Performance Dashboard
-- Target RDBMS: Oracle Database 19c / 21c / 23ai (XE / Free)
-- =============================================================================

-- Clean up existing objects (safe re-run)
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE FACT_SALES CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DIM_LOCATIONS CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DIM_PRODUCTS CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE DIM_CUSTOMERS CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN IF SQLCODE != -942 THEN RAISE; END IF;
END;
/

-- -----------------------------------------------------------------------------
-- 1. Dimension Table: DIM_CUSTOMERS
-- -----------------------------------------------------------------------------
CREATE TABLE DIM_CUSTOMERS (
    customer_id     VARCHAR2(20)  NOT NULL,
    customer_name   VARCHAR2(120) NOT NULL,
    segment         VARCHAR2(40)  NOT NULL,
    CONSTRAINT pk_dim_customers PRIMARY KEY (customer_id),
    CONSTRAINT chk_cust_segment CHECK (segment IN ('Consumer', 'Corporate', 'Home Office'))
);

-- -----------------------------------------------------------------------------
-- 2. Dimension Table: DIM_PRODUCTS
-- -----------------------------------------------------------------------------
CREATE TABLE DIM_PRODUCTS (
    product_id      VARCHAR2(30)  NOT NULL,
    product_name    VARCHAR2(250) NOT NULL,
    category        VARCHAR2(50)  NOT NULL,
    sub_category    VARCHAR2(50)  NOT NULL,
    CONSTRAINT pk_dim_products PRIMARY KEY (product_id)
);

-- -----------------------------------------------------------------------------
-- 3. Dimension Table: DIM_LOCATIONS
-- -----------------------------------------------------------------------------
CREATE TABLE DIM_LOCATIONS (
    location_id     NUMBER(10)    NOT NULL,
    country         VARCHAR2(60)  NOT NULL,
    region          VARCHAR2(30)  NOT NULL,
    state           VARCHAR2(60)  NOT NULL,
    city            VARCHAR2(80)  NOT NULL,
    postal_code     VARCHAR2(15)  NOT NULL,
    CONSTRAINT pk_dim_locations PRIMARY KEY (location_id),
    CONSTRAINT uq_dim_location UNIQUE (country, region, state, city, postal_code)
);

-- -----------------------------------------------------------------------------
-- 4. Fact Table: FACT_SALES
-- -----------------------------------------------------------------------------
CREATE TABLE FACT_SALES (
    line_id           NUMBER(10)    NOT NULL,
    order_id          VARCHAR2(30)  NOT NULL,
    order_date        DATE          NOT NULL,
    ship_date         DATE          NOT NULL,
    ship_mode         VARCHAR2(40)  NOT NULL,
    customer_id       VARCHAR2(20)  NOT NULL,
    product_id        VARCHAR2(30)  NOT NULL,
    location_id       NUMBER(10)    NOT NULL,
    quantity          NUMBER(6)     NOT NULL,
    unit_price        NUMBER(12,4)  NOT NULL,
    gross_sales       NUMBER(14,4)  NOT NULL,
    discount          NUMBER(5,4)   NOT NULL,
    discount_amount   NUMBER(14,4)  NOT NULL,
    sales             NUMBER(14,4)  NOT NULL,
    profit            NUMBER(14,4)  NOT NULL,
    profit_margin_pct NUMBER(8,2)   NOT NULL,
    shipping_days     NUMBER(5)     NOT NULL,
    order_year        NUMBER(4)     NOT NULL,
    order_quarter     NUMBER(1)     NOT NULL,
    order_month       NUMBER(2)     NOT NULL,
    order_year_month  CHAR(7)       NOT NULL,
    is_profitable     NUMBER(1)     NOT NULL,
    is_sales_outlier  NUMBER(1)     NOT NULL,
    CONSTRAINT pk_fact_sales PRIMARY KEY (line_id),
    CONSTRAINT fk_fact_customer FOREIGN KEY (customer_id) REFERENCES DIM_CUSTOMERS(customer_id),
    CONSTRAINT fk_fact_product  FOREIGN KEY (product_id)  REFERENCES DIM_PRODUCTS(product_id),
    CONSTRAINT fk_fact_location FOREIGN KEY (location_id) REFERENCES DIM_LOCATIONS(location_id),
    CONSTRAINT chk_fact_qty       CHECK (quantity > 0),
    CONSTRAINT chk_fact_sales     CHECK (sales > 0),
    CONSTRAINT chk_fact_discount  CHECK (discount >= 0 AND discount < 1),
    CONSTRAINT chk_fact_dates     CHECK (ship_date >= order_date),
    CONSTRAINT chk_fact_flags     CHECK (is_profitable IN (0, 1) AND is_sales_outlier IN (0, 1))
);

-- -----------------------------------------------------------------------------
-- 5. Performance Indexes (Justified for BI Joins, Slicers, and Time-Series)
-- -----------------------------------------------------------------------------
CREATE INDEX idx_fact_order_date  ON FACT_SALES (order_date);
CREATE INDEX idx_fact_year_month  ON FACT_SALES (order_year, order_month);
CREATE INDEX idx_fact_customer_id ON FACT_SALES (customer_id);
CREATE INDEX idx_fact_product_id  ON FACT_SALES (product_id);
CREATE INDEX idx_fact_location_id ON FACT_SALES (location_id);
CREATE INDEX idx_fact_order_id    ON FACT_SALES (order_id);
CREATE INDEX idx_loc_region       ON DIM_LOCATIONS (region);
CREATE INDEX idx_prod_category    ON DIM_PRODUCTS (category, sub_category);
