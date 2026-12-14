# Data Dictionary — Sales Performance Dashboard

## 1. Raw Dataset (`data/raw/retail_sales_raw.csv`)
- **Source**: Public **Sample - Superstore** retail transactions dataset (US retail orders).
- **Licensing & Attribution**: Widely distributed educational/public retail analytics dataset (Tableau / Kaggle Superstore benchmark). Used strictly for academic and portfolio demonstration.
- **Limitations**:
  - Covers US retail orders over a fixed historical 4-year window (2014–2017).
  - Contains no customer acquisition cost (CAC), marketing spend, or inventory stock-on-hand fields.
  - `Sales` represents net line-item revenue after discount; `Unit Price` is derived mathematically from `Sales`, `Discount`, and `Quantity`.

## 2. Normalized Star Schema (`data/processed/` & Oracle DB)

### `FACT_SALES` (`fact_sales.csv`)
| Column | Data Type | Description |
| --- | --- | --- |
| `line_id` | INTEGER (PK) | Deterministic surrogate primary key for each order line item. |
| `order_id` | VARCHAR2(30) | Unique order identifier (multiple lines can share one `order_id`). |
| `order_date` | DATE | Date the order was placed (`YYYY-MM-DD`). |
| `ship_date` | DATE | Date the order was shipped (`>= order_date`). |
| `ship_mode` | VARCHAR2(40) | Shipping tier (`Standard Class`, `Second Class`, `First Class`, `Same Day`). |
| `customer_id` | VARCHAR2(20) (FK) | Foreign key to `DIM_CUSTOMERS`. |
| `product_id` | VARCHAR2(30) (FK) | Foreign key to `DIM_PRODUCTS`. |
| `location_id` | INTEGER (FK) | Foreign key to `DIM_LOCATIONS`. |
| `quantity` | INTEGER | Units sold (`> 0`). |
| `unit_price` | NUMBER(12,4) | Derived list price per unit (`gross_sales / quantity`). |
| `gross_sales` | NUMBER(14,4) | Pre-discount revenue (`sales / (1 - discount)`). |
| `discount` | NUMBER(5,4) | Discount rate as a decimal (`0.00` to `< 1.00`). |
| `discount_amount` | NUMBER(14,4) | Dollar discount given (`gross_sales - sales`). |
| `sales` | NUMBER(14,4) | Net revenue after discount (`> 0`). |
| `profit` | NUMBER(14,4) | Net profit (can be negative for loss-making discounted lines). |
| `profit_margin_pct` | NUMBER(8,2) | `(profit / sales) * 100`. |
| `shipping_days` | INTEGER | Fulfillment lead time in days (`ship_date - order_date`). |
| `order_year` | INTEGER | Calendar year of `order_date`. |
| `order_quarter` | INTEGER | Calendar quarter (`1`–`4`). |
| `order_month` | INTEGER | Calendar month (`1`–`12`). |
| `order_year_month` | CHAR(7) | `YYYY-MM` period key for time-series sorting. |
| `is_profitable` | BOOLEAN / NUMBER(1) | `True` (`1`) if `profit > 0`, else `False` (`0`). |
| `is_sales_outlier` | BOOLEAN / NUMBER(1) | `True` (`1`) if `sales > Q3 + 1.5 * IQR` (flagged, not deleted). |

### `DIM_CUSTOMERS` (`dim_customers.csv`)
| Column | Data Type | Description |
| --- | --- | --- |
| `customer_id` | VARCHAR2(20) (PK) | Unique customer identifier. |
| `customer_name` | VARCHAR2(120) | Customer full name. |
| `segment` | VARCHAR2(40) | Customer segment (`Consumer`, `Corporate`, `Home Office`). |

### `DIM_PRODUCTS` (`dim_products.csv`)
| Column | Data Type | Description |
| --- | --- | --- |
| `product_id` | VARCHAR2(30) (PK) | Unique product SKU identifier. |
| `product_name` | VARCHAR2(250) | Product description. |
| `category` | VARCHAR2(50) | Top-level category (`Furniture`, `Office Supplies`, `Technology`). |
| `sub_category` | VARCHAR2(50) | Product sub-category (17 distinct sub-categories). |

### `DIM_LOCATIONS` (`dim_locations.csv`)
| Column | Data Type | Description |
| --- | --- | --- |
| `location_id` | INTEGER (PK) | Surrogate location key. |
| `country` | VARCHAR2(60) | Country name (`United States`). |
| `region` | VARCHAR2(30) | Sales region (`West`, `East`, `Central`, `South`). |
| `state` | VARCHAR2(60) | US State. |
| `city` | VARCHAR2(80) | City name. |
| `postal_code` | VARCHAR2(15) | Zero-padded 5-digit ZIP code (`00000` if missing). |
