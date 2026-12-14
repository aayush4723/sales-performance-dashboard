"""Oracle Database bulk loader using python-oracledb."""

from pathlib import Path
import pandas as pd

from src.utils.config import PipelineConfig
from src.utils.logger import get_logger

logger = get_logger(__name__)


def load_to_oracle(
    tables: dict[str, pd.DataFrame],
    config: PipelineConfig,
    batch_size: int = 1000,
) -> dict[str, int]:
    """Load normalized dimension and fact tables into Oracle Database.

    Requires a reachable Oracle instance and ``ORACLE_PASSWORD`` configured.
    Tables must already exist (created via ``sql/01_ddl_schema.sql``).

    Args:
        tables: Dictionary with ``dim_customers``, ``dim_products``,
            ``dim_locations``, and ``fact_sales``.
        config: Pipeline configuration containing Oracle credentials and DSN.
        batch_size: Number of rows per ``executemany`` batch.

    Returns:
        Dictionary of table name to inserted row count.
    """
    try:
        import oracledb
    except ImportError as exc:
        raise RuntimeError("python-oracledb is not installed.") from exc

    if not config.oracle_password:
        raise ValueError(
            "ORACLE_PASSWORD is not set. Configure .env before running Oracle load."
        )

    if config.oracle_client_lib_dir:
        oracledb.init_oracle_client(lib_dir=config.oracle_client_lib_dir)

    inserted_counts: dict[str, int] = {}

    with oracledb.connect(
        user=config.oracle_user,
        password=config.oracle_password,
        dsn=config.oracle_dsn,
    ) as conn:
        with conn.cursor() as cur:
            # Clear tables in reverse FK dependency order
            for tbl in ("FACT_SALES", "DIM_LOCATIONS", "DIM_PRODUCTS", "DIM_CUSTOMERS"):
                cur.execute(f"DELETE FROM {tbl}")

            # 1. DIM_CUSTOMERS
            cust_rows = list(
                tables["dim_customers"][["customer_id", "customer_name", "segment"]].itertuples(
                    index=False, name=None
                )
            )
            cur.executemany(
                "INSERT INTO DIM_CUSTOMERS (customer_id, customer_name, segment) VALUES (:1, :2, :3)",
                cust_rows,
            )
            inserted_counts["DIM_CUSTOMERS"] = len(cust_rows)

            # 2. DIM_PRODUCTS
            prod_rows = list(
                tables["dim_products"][
                    ["product_id", "product_name", "category", "sub_category"]
                ].itertuples(index=False, name=None)
            )
            cur.executemany(
                "INSERT INTO DIM_PRODUCTS (product_id, product_name, category, sub_category) VALUES (:1, :2, :3, :4)",
                prod_rows,
            )
            inserted_counts["DIM_PRODUCTS"] = len(prod_rows)

            # 3. DIM_LOCATIONS
            loc_rows = list(
                tables["dim_locations"][
                    ["location_id", "country", "region", "state", "city", "postal_code"]
                ].itertuples(index=False, name=None)
            )
            cur.executemany(
                "INSERT INTO DIM_LOCATIONS (location_id, country, region, state, city, postal_code) VALUES (:1, :2, :3, :4, :5, :6)",
                loc_rows,
            )
            inserted_counts["DIM_LOCATIONS"] = len(loc_rows)

            # 4. FACT_SALES (batched)
            fact_df = tables["fact_sales"].copy()
            fact_df["order_date"] = pd.to_datetime(fact_df["order_date"]).dt.to_pydatetime()
            fact_df["ship_date"] = pd.to_datetime(fact_df["ship_date"]).dt.to_pydatetime()
            fact_df["is_profitable"] = fact_df["is_profitable"].astype(int)
            fact_df["is_sales_outlier"] = fact_df["is_sales_outlier"].astype(int)

            fact_cols = [
                "line_id",
                "order_id",
                "order_date",
                "ship_date",
                "ship_mode",
                "customer_id",
                "product_id",
                "location_id",
                "quantity",
                "unit_price",
                "gross_sales",
                "discount",
                "discount_amount",
                "sales",
                "profit",
                "profit_margin_pct",
                "shipping_days",
                "order_year",
                "order_quarter",
                "order_month",
                "order_year_month",
                "is_profitable",
                "is_sales_outlier",
            ]
            placeholders = ", ".join(f":{i}" for i in range(1, len(fact_cols) + 1))
            sql = f"INSERT INTO FACT_SALES ({', '.join(fact_cols)}) VALUES ({placeholders})"

            rows = list(fact_df[fact_cols].itertuples(index=False, name=None))
            for start in range(0, len(rows), batch_size):
                cur.executemany(sql, rows[start : start + batch_size])
            inserted_counts["FACT_SALES"] = len(rows)

        conn.commit()
    logger.info("Oracle load succeeded: %s", inserted_counts)
    return inserted_counts
