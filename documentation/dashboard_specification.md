# Power BI Dashboard Specification & Build Guide

> [!NOTE]
> Power BI Desktop is not installed in this environment, so a binary `.pbix` file is not pre-generated. All cleaned star-schema CSVs (`data/processed/`), Power Query M scripts (`power_query_m_scripts.pq`), and DAX measures (`dax_measures.dax`) are provided below for 1-to-1 reproduction in Power BI Desktop.

## 1. Star Schema Data Model

```mermaid
erDiagram
    FACT_SALES }o--|| DIM_CUSTOMERS : "customer_id (M:1)"
    FACT_SALES }o--|| DIM_PRODUCTS  : "product_id (M:1)"
    FACT_SALES }o--|| DIM_LOCATIONS : "location_id (M:1)"
    FACT_SALES }o--|| DIM_DATE      : "order_date -> Date (M:1)"
```

### Relationships (Single Cross-Filter Direction)
| From Table (Many) | To Table (One) | Cardinality | Active |
| --- | --- | --- | --- |
| `fact_sales[customer_id]` | `dim_customers[customer_id]` | Many-to-One (`*:1`) | Yes |
| `fact_sales[product_id]` | `dim_products[product_id]` | Many-to-One (`*:1`) | Yes |
| `fact_sales[location_id]` | `dim_locations[location_id]` | Many-to-One (`*:1`) | Yes |
| `fact_sales[order_date]` | `Dim_Date[Date]` | Many-to-One (`*:1`) | Yes |

Mark `Dim_Date` as the **Date Table** (`Table tools -> Mark as date table -> Date`).

---

## 2. Color Theme & Formatting Standards
- **Primary Navy**: `#1F4E78` (Headers, primary bars, KPI accents)
- **Secondary Blue**: `#2E75B6` (Secondary series, regional bars)
- **Highlight Orange**: `#ED7D31` (Top product / alert highlights)
- **Positive Green**: `#2E8B57` (Positive profit / YoY growth)
- **Negative Red**: `#C0392B` (Loss-making sub-categories / negative margin)
- **Currency Format**: `$#,##0.00` (cards) / `$#,##0` (axis labels)
- **Percentage Format**: `0.00%`

---

## 3. Report Pages (5 Interactive Views)

### Page 1: Executive Overview
- **Top Slicers**: `Dim_Date[Date]` (Between), `dim_locations[region]`, `dim_products[category]`
- **KPI Cards (Top Row)**: `[Total Revenue]`, `[Total Profit]`, `[Profit Margin %]`, `[Total Orders]`, `[Average Order Value]`, `[Total Quantity]`
- **Visuals**:
  - Line & Clustered Column Chart: Monthly `[Total Revenue]` & `[Total Profit]` by `Dim_Date[Year-Month]` (Drill-down: `Year -> Quarter -> Month Name`)
  - Horizontal Bar Chart: `[Total Revenue]` by `dim_locations[region]`
  - Donut Chart: `[Total Revenue]` by `dim_products[category]`

### Page 2: Regional Performance
- **Slicers**: `Dim_Date[Year]`, `dim_products[category]`
- **Visuals**:
  - Filled Map / Bubble Map: `dim_locations[state]` & `dim_locations[city]` sized by `[Total Revenue]`, color-coded by `[Profit Margin %]`
  - Matrix Table: Hierarchy `Region -> State -> City` with `[Total Revenue]`, `[Total Profit]`, `[Profit Margin %]`, `[Total Orders]`
  - Top 15 Cities Clustered Bar Chart

### Page 3: Product & Category Analysis
- **Slicers**: `dim_locations[region]`, `Dim_Date[Year]`
- **Visuals**:
  - Decomposition Tree or Stacked Bar: `Category -> Sub-Category -> Product Name` by `[Total Revenue]`
  - Clustered Bar Chart: Sub-Category `[Total Profit]` (conditional formatting: green if `>= 0`, red if `< 0`)
  - Top 10 Products Table (`Top N` visual-level filter on `dim_products[product_name]` by `[Total Revenue]`) with `[Top Product Revenue]`
  - Scatter Plot: `[Average Discount %]` (X) vs `[Profit Margin %]` (Y) by `Sub-Category`

### Page 4: Customer Insights
- **Slicers**: `dim_customers[segment]`, `dim_locations[region]`
- **Visuals**:
  - KPI Cards: `DISTINCTCOUNT(dim_customers[customer_id])`, `[Average Order Value]`
  - Stacked Column Chart: `[Total Revenue]` & `[Total Profit]` by `dim_customers[segment]`
  - Top 10 Customers Table: `Customer Name`, `Segment`, `[Total Orders]`, `[Total Revenue]`, `[Revenue Share %]`

### Page 5: Sales Trends & Time Intelligence
- **Slicers**: `dim_locations[region]`, `dim_products[category]`
- **Visuals**:
  - Line Chart: `[Total Revenue]` vs `[Previous Period Revenue]` by `Dim_Date[Year-Month]`
  - Waterfall / Column Chart: `[YoY Revenue Growth %]` by `Dim_Date[Year]` and `Dim_Date[Quarter]`
  - Custom Tooltip Page (`Tooltip_Order_Detail`): Shows `[Total Orders]`, `[Total Quantity]`, `[Average Discount %]`, and `[Loss Making Line Items]` on hover.

---

## 4. Step-by-Step Setup in Power BI Desktop
1. Run `python -m src.main` to generate fresh CSVs in `data/processed/`.
2. Open **Power BI Desktop** -> `Get Data -> Blank Query` -> Open **Advanced Editor**.
3. Paste each query from `powerbi/power_query_m_scripts.pq`, replacing `<PROJECT_ROOT>` with your local folder path.
4. Click **Close & Apply**.
5. In **Model View**, verify the 4 Star Schema relationships above and mark `Dim_Date` as the Date Table.
6. Create a `_Measures` table (`Home -> Enter Data`) and paste each measure from `powerbi/dax_measures.dax`.
7. Build the 5 report pages and verify that `[Total Revenue]`, `[Total Orders]`, and `[Average Order Value]` match `reports/analytics_summary.json`.
