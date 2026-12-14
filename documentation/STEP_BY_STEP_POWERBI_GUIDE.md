# Click-by-Click Power BI Desktop Build & Screenshot Guide

> **Note**: `.pbix` files can only be created inside **Power BI Desktop** (there is no command-line tool to auto-generate `.pbix` visuals). Follow these exact steps—your data is already 100% cleaned and ready in `data/processed/`.

---

## Phase 1: Load the 4 Cleaned CSV Tables (3 Minutes)
1. Open **Power BI Desktop** (Start Menu -> **Power BI Desktop**). Close the welcome pop-up.
2. On the **Home** ribbon, click **Get Data** -> **Text/CSV**.
3. Go to:
   `C:\Users\aayus\Downloads\Python Project\data\processed\`
4. Load these **4 files** one by one (click **Load** each time):
   - `fact_sales.csv`
   - `dim_customers.csv`
   - `dim_products.csv`
   - `dim_locations.csv`

---

## Phase 2: Create the Date Table (`Dim_Date`) (2 Minutes)
1. On the **Home** ribbon, click **New Table** (or go to **Modeling** -> **New Table**).
2. Paste this DAX formula and press **Enter**:
   ```dax
   Dim_Date = 
   ADDCOLUMNS(
       CALENDAR(MIN(fact_sales[order_date]), MAX(fact_sales[order_date])),
       "Year", YEAR([Date]),
       "Quarter", "Q" & QUARTER([Date]),
       "Month Number", MONTH([Date]),
       "Month Name", FORMAT([Date], "MMM"),
       "Year-Month", FORMAT([Date], "yyyy-MM")
   )
   ```
3. With `Dim_Date` selected in the Data pane, go to **Table tools** -> **Mark as date table** -> choose column **`Date`** -> click **OK**.
4. In `Dim_Date`, click **`Month Name`** -> **Column tools** -> **Sort by column** -> **`Month Number`** (so months sort Jan–Dec, not alphabetically!).

---

## Phase 3: Connect the Star Schema Relationships (2 Minutes)
1. Click the **Model view** icon on the left sidebar (3rd icon, looks like connected boxes).
2. Drag and drop to create these **4 relationships** (Many-to-One `*:1`):
   - `fact_sales[customer_id]` ➔ `dim_customers[customer_id]`
   - `fact_sales[product_id]` ➔ `dim_products[product_id]`
   - `fact_sales[location_id]` ➔ `dim_locations[location_id]`
   - `fact_sales[order_date]` ➔ `Dim_Date[Date]`
3. **Screenshot 1 (For Class!)**: Take a screenshot of **Model View** showing the 4-table Star Schema!

---

## Phase 4: Add the DAX Measures (3 Minutes)
1. Click the **Report view** icon (1st icon on the left sidebar).
2. Click **Home** -> **Enter data** -> name the table `_Measures` -> click **Load**.
3. Click on `_Measures` in the Data pane -> click **New measure** (top ribbon) and paste each measure from `powerbi/dax_measures.dax`:
   - `Total Revenue = SUM(fact_sales[sales])` *(Format as `$` Currency, 2 decimals)*
   - `Total Profit = SUM(fact_sales[profit])` *(Format as `$` Currency, 2 decimals)*
   - `Profit Margin % = DIVIDE([Total Profit], [Total Revenue], 0)` *(Format as `%`, 2 decimals)*
   - `Total Orders = DISTINCTCOUNT(fact_sales[order_id])` *(Format as Whole Number, comma)*
   - `Total Quantity = SUM(fact_sales[quantity])` *(Format as Whole Number, comma)*
   - `Average Order Value = DIVIDE([Total Revenue], [Total Orders], 0)` *(Format as `$` Currency, 2 decimals)*
   - `Previous Period Revenue = CALCULATE([Total Revenue], DATEADD(Dim_Date[Date], -1, MONTH))`
   - `Revenue Growth % = DIVIDE([Total Revenue] - [Previous Period Revenue], [Previous Period Revenue], BLANK())` *(Format as `%`)*

> **Quick Check**: Drop a **Card** visual on the canvas and put `Total Revenue` in it. It MUST show **`$2.30M`** (`$2,296,919.49`). That proves your data matches Python & SQL 100%!

---

## Phase 5: Build the Dashboard Pages (10 Minutes)

### Page 1: Rename `Page 1` ➔ `Executive Overview`
1. **Title**: Insert -> Text box -> type `Retail Sales Performance Dashboard` (Bold, 20pt, Navy `#1F4E78`).
2. **Top Slicers** (3 Slicer visuals across the top):
   - Slicer 1: `Dim_Date[Date]` (Style: Between)
   - Slicer 2: `dim_locations[region]` (Style: Dropdown or Tile)
   - Slicer 3: `dim_products[category]` (Style: Dropdown or Tile)
3. **KPI Cards Row** (5 Card visuals below slicers):
   - `Total Revenue` (`$2.30M`)
   - `Total Profit` (`$286.41K`)
   - `Profit Margin %` (`12.47%`)
   - `Total Orders` (`5,009`)
   - `Average Order Value` (`$458.56`)
4. **Main Charts** (2x2 grid below KPIs):
   - **Line and clustered column chart**: X-axis = `Dim_Date[Year-Month]`, Column Y-axis = `Total Revenue`, Line Y-axis = `Total Profit`.
   - **Clustered bar chart**: Y-axis = `dim_locations[region]`, X-axis = `Total Revenue`.
   - **Donut chart**: Legend = `dim_products[category]`, Values = `Total Revenue`.
   - **Clustered bar chart (Top 10 Products)**: Y-axis = `dim_products[product_name]`, X-axis = `Total Revenue`. In **Filters pane** -> `product_name` -> Filter type: **Top N** -> Show **Top 10** by value **`Total Revenue`** -> Apply filter.
5. **Screenshot 2**: Capture full **Executive Overview** page!

### Page 2: `+` New Page ➔ `Regional & Category Deep Dive`
- **Filled Map** (or Bubble Map): Location = `dim_locations[state]`, Bubble size = `Total Revenue`.
- **Clustered bar chart (Sub-Category Profit)**: Y-axis = `dim_products[sub_category]`, X-axis = `Total Profit` (clearly shows **Tables** and **Bookcases** in negative!).
- **Matrix**: Rows = `dim_locations[region]` -> `dim_locations[state]` -> `dim_locations[city]` (enables drill-down!), Values = `Total Revenue`, `Total Profit`, `Profit Margin %`, `Total Orders`.
- **Screenshot 3**: Capture **Regional & Category Deep Dive** page!

### Page 3: `+` New Page ➔ `Customer & Trend Insights`
- **Clustered column chart**: X-axis = `dim_customers[segment]`, Y-axis = `Total Revenue` and `Total Profit`.
- **Table (Top 10 Customers)**: Columns = `dim_customers[customer_name]`, `dim_customers[segment]`, `Total Orders`, `Total Revenue`, `Total Profit`. Filter `customer_name` by **Top N (Top 10)** by `Total Revenue`.
- **Line chart (Actual vs Previous Month)**: X-axis = `Dim_Date[Year-Month]`, Y-axis = `Total Revenue` and `Previous Period Revenue`.
- **Screenshot 4**: Capture **Customer & Trend Insights** page!

---

## Phase 6: Save & Take Your Class Screenshots
1. Save the file as:
   `C:\Users\aayus\Downloads\Python Project\powerbi\Sales_Performance_Dashboard.pbix`
2. **Recommended Screenshots for Your Report / Viva / Friends**:
   - **Screenshot 1**: Model View (4-table Star Schema with relationships)
   - **Screenshot 2**: `Executive Overview` page (full screen, no slicers filtered)
   - **Screenshot 3**: `Executive Overview` with **Region = West** or **Category = Furniture** clicked (proves interactivity!)
   - **Screenshot 4**: `Regional & Category Deep Dive` page (showing map + loss-making sub-categories)
   - **Screenshot 5**: `Customer & Trend Insights` page
