"""Normalize cleaned retail sales data into star/3NF dimension and fact tables."""

from pathlib import Path
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


def build_normalized_tables(clean_df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Split cleaned transaction DataFrame into normalized dimension and fact tables.

    Tables produced:
        - ``dim_customers``: Unique ``customer_id``, ``customer_name``, ``segment``
        - ``dim_products``: Unique ``product_id``, ``product_name``, ``category``, ``sub_category``
        - ``dim_locations``: Unique ``location_id``, ``country``, ``region``, ``state``, ``city``, ``postal_code``
        - ``fact_sales``: Line-item facts referencing customer, product, and location keys

    Args:
        clean_df: Cleaned & feature-engineered sales DataFrame.

    Returns:
        Dictionary mapping table name to its normalized DataFrame.
    """
    dim_customers = (
        clean_df[["customer_id", "customer_name", "segment"]]
        .drop_duplicates(subset=["customer_id"], keep="first")
        .sort_values("customer_id")
        .reset_index(drop=True)
    )

    dim_products = (
        clean_df[["product_id", "product_name", "category", "sub_category"]]
        .drop_duplicates(subset=["product_id"], keep="first")
        .sort_values("product_id")
        .reset_index(drop=True)
    )

    loc_cols = ["country", "region", "state", "city", "postal_code"]
    dim_locations = (
        clean_df[loc_cols]
        .drop_duplicates()
        .sort_values(loc_cols)
        .reset_index(drop=True)
    )
    dim_locations.insert(0, "location_id", range(1, len(dim_locations) + 1))

    merged = clean_df.merge(dim_locations, on=loc_cols, how="left")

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
    fact_sales = merged[fact_cols].copy()

    logger.info(
        "Built normalized tables: dim_customers=%d, dim_products=%d, dim_locations=%d, fact_sales=%d",
        len(dim_customers),
        len(dim_products),
        len(dim_locations),
        len(fact_sales),
    )

    return {
        "dim_customers": dim_customers,
        "dim_products": dim_products,
        "dim_locations": dim_locations,
        "fact_sales": fact_sales,
    }


def export_processed_csvs(
    clean_df: pd.DataFrame,
    tables: dict[str, pd.DataFrame],
    output_dir: Path | str,
) -> dict[str, Path]:
    """Export cleaned flat dataset and normalized tables to CSV."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    exported: dict[str, Path] = {}
    flat_path = out_dir / "retail_sales_cleaned.csv"
    clean_df.to_csv(flat_path, index=False)
    exported["retail_sales_cleaned"] = flat_path

    for name, tbl_df in tables.items():
        path = out_dir / f"{name}.csv"
        tbl_df.to_csv(path, index=False)
        exported[name] = path

    logger.info("Exported %d processed CSV files to %s", len(exported), out_dir)
    return exported
