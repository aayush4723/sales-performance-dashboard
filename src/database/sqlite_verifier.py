"""Local SQLite relational mirror for SQL validation & Python-vs-SQL reconciliation."""

from pathlib import Path
import sqlite3
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


def load_to_sqlite_and_reconcile(
    tables: dict[str, pd.DataFrame],
    db_path: Path | str,
) -> dict:
    """Create normalized SQLite tables with PK/FK constraints and reconcile KPIs.

    This mirrors the Oracle schema locally so SQL queries (joins, CTEs,
    GROUP BY, window functions) can be executed and reconciled against Python
    even in environments without an Oracle Database server.
    """
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()

    with sqlite3.connect(path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(
            """
            CREATE TABLE dim_customers (
                customer_id TEXT PRIMARY KEY,
                customer_name TEXT NOT NULL,
                segment TEXT NOT NULL
            );
            CREATE TABLE dim_products (
                product_id TEXT PRIMARY KEY,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                sub_category TEXT NOT NULL
            );
            CREATE TABLE dim_locations (
                location_id INTEGER PRIMARY KEY,
                country TEXT NOT NULL,
                region TEXT NOT NULL,
                state TEXT NOT NULL,
                city TEXT NOT NULL,
                postal_code TEXT NOT NULL
            );
            CREATE TABLE fact_sales (
                line_id INTEGER PRIMARY KEY,
                order_id TEXT NOT NULL,
                order_date TEXT NOT NULL,
                ship_date TEXT NOT NULL,
                ship_mode TEXT NOT NULL,
                customer_id TEXT NOT NULL REFERENCES dim_customers(customer_id),
                product_id TEXT NOT NULL REFERENCES dim_products(product_id),
                location_id INTEGER NOT NULL REFERENCES dim_locations(location_id),
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                unit_price REAL NOT NULL,
                gross_sales REAL NOT NULL,
                discount REAL NOT NULL CHECK (discount >= 0 AND discount < 1),
                discount_amount REAL NOT NULL,
                sales REAL NOT NULL CHECK (sales > 0),
                profit REAL NOT NULL,
                profit_margin_pct REAL NOT NULL,
                shipping_days INTEGER NOT NULL,
                order_year INTEGER NOT NULL,
                order_quarter INTEGER NOT NULL,
                order_month INTEGER NOT NULL,
                order_year_month TEXT NOT NULL,
                is_profitable INTEGER NOT NULL,
                is_sales_outlier INTEGER NOT NULL
            );
            """
        )

        tables["dim_customers"].to_sql("dim_customers", conn, if_exists="append", index=False)
        tables["dim_products"].to_sql("dim_products", conn, if_exists="append", index=False)
        tables["dim_locations"].to_sql("dim_locations", conn, if_exists="append", index=False)

        fact_copy = tables["fact_sales"].copy()
        fact_copy["order_date"] = pd.to_datetime(fact_copy["order_date"]).dt.strftime("%Y-%m-%d")
        fact_copy["ship_date"] = pd.to_datetime(fact_copy["ship_date"]).dt.strftime("%Y-%m-%d")
        fact_copy["is_profitable"] = fact_copy["is_profitable"].astype(int)
        fact_copy["is_sales_outlier"] = fact_copy["is_sales_outlier"].astype(int)
        fact_copy.to_sql("fact_sales", conn, if_exists="append", index=False)

        cur = conn.cursor()
        row_counts = {
            "dim_customers": cur.execute("SELECT COUNT(*) FROM dim_customers").fetchone()[0],
            "dim_products": cur.execute("SELECT COUNT(*) FROM dim_products").fetchone()[0],
            "dim_locations": cur.execute("SELECT COUNT(*) FROM dim_locations").fetchone()[0],
            "fact_sales": cur.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0],
        }

        kpi_row = cur.execute(
            """
            SELECT
                ROUND(SUM(sales), 2) AS total_revenue,
                ROUND(SUM(profit), 2) AS total_profit,
                COUNT(DISTINCT order_id) AS total_orders,
                SUM(quantity) AS total_quantity,
                ROUND(SUM(sales) / COUNT(DISTINCT order_id), 2) AS aov
            FROM fact_sales
            """
        ).fetchone()

        top_region = cur.execute(
            """
            WITH regional_totals AS (
                SELECT l.region, ROUND(SUM(f.sales), 2) AS revenue
                FROM fact_sales f
                JOIN dim_locations l ON f.location_id = l.location_id
                GROUP BY l.region
            )
            SELECT region, revenue,
                   RANK() OVER (ORDER BY revenue DESC) AS rnk
            FROM regional_totals
            ORDER BY rnk
            LIMIT 1
            """
        ).fetchone()

    reconciliation = {
        "sqlite_db_path": str(path),
        "table_row_counts": row_counts,
        "sql_kpis": {
            "total_revenue": kpi_row[0],
            "total_profit": kpi_row[1],
            "total_orders": kpi_row[2],
            "total_quantity": kpi_row[3],
            "average_order_value": kpi_row[4],
        },
        "top_region_sql": {"region": top_region[0], "revenue": top_region[1], "rank": top_region[2]},
    }
    logger.info("SQLite mirror & SQL reconciliation complete: %s", reconciliation["sql_kpis"])
    return reconciliation
