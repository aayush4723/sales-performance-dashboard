// =============================================================================
// File: powerbi/power_query_m_scripts.pq
// Purpose: Power Query (M) Ingestion & Calendar Table Scripts for Power BI
// Replace <PROJECT_ROOT> with your local path, e.g. C:\Users\aayus\Downloads\Python Project
// =============================================================================

// 1. fact_sales
let
    Source = Csv.Document(
        File.Contents("<PROJECT_ROOT>\data\processed\fact_sales.csv"),
        [Delimiter=",", Columns=23, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedType = Table.TransformColumnTypes(PromotedHeaders, {
        {"line_id", Int64.Type},
        {"order_id", type text},
        {"order_date", type date},
        {"ship_date", type date},
        {"ship_mode", type text},
        {"customer_id", type text},
        {"product_id", type text},
        {"location_id", Int64.Type},
        {"quantity", Int64.Type},
        {"unit_price", type number},
        {"gross_sales", type number},
        {"discount", type number},
        {"discount_amount", type number},
        {"sales", type number},
        {"profit", type number},
        {"profit_margin_pct", type number},
        {"shipping_days", Int64.Type},
        {"order_year", Int64.Type},
        {"order_quarter", Int64.Type},
        {"order_month", Int64.Type},
        {"order_year_month", type text},
        {"is_profitable", type logical},
        {"is_sales_outlier", type logical}
    })
in
    ChangedType

// 2. dim_customers
let
    Source = Csv.Document(
        File.Contents("<PROJECT_ROOT>\data\processed\dim_customers.csv"),
        [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedType = Table.TransformColumnTypes(PromotedHeaders, {
        {"customer_id", type text},
        {"customer_name", type text},
        {"segment", type text}
    })
in
    ChangedType

// 3. dim_products
let
    Source = Csv.Document(
        File.Contents("<PROJECT_ROOT>\data\processed\dim_products.csv"),
        [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedType = Table.TransformColumnTypes(PromotedHeaders, {
        {"product_id", type text},
        {"product_name", type text},
        {"category", type text},
        {"sub_category", type text}
    })
in
    ChangedType

// 4. dim_locations
let
    Source = Csv.Document(
        File.Contents("<PROJECT_ROOT>\data\processed\dim_locations.csv"),
        [Delimiter=",", Columns=6, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedType = Table.TransformColumnTypes(PromotedHeaders, {
        {"location_id", Int64.Type},
        {"country", type text},
        {"region", type text},
        {"state", type text},
        {"city", type text},
        {"postal_code", type text}
    })
in
    ChangedType

// 5. Dim_Date (Calendar Dimension)
let
    StartDate = List.Min(fact_sales[order_date]),
    EndDate = List.Max(fact_sales[order_date]),
    DayCount = Duration.Days(EndDate - StartDate) + 1,
    DateList = List.Dates(StartDate, DayCount, #duration(1,0,0,0)),
    DateTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}),
    ChangedType = Table.TransformColumnTypes(DateTable, {{"Date", type date}}),
    AddYear = Table.AddColumn(ChangedType, "Year", each Date.Year([Date]), Int64.Type),
    AddQuarter = Table.AddColumn(AddYear, "Quarter", each "Q" & Text.From(Date.QuarterOfYear([Date])), type text),
    AddMonthNum = Table.AddColumn(AddQuarter, "Month Number", each Date.Month([Date]), Int64.Type),
    AddMonthName = Table.AddColumn(AddMonthNum, "Month Name", each Date.MonthName([Date]), type text),
    AddYearMonth = Table.AddColumn(AddMonthName, "Year-Month", each Date.ToText([Date], "yyyy-MM"), type text)
in
    AddYearMonth
