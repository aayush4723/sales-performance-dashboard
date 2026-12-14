"""Data cleaning and standardization for retail sales transactions."""

import re
import numpy as np
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


def _to_snake_case(name: str) -> str:
    """Convert column headers like 'Sub-Category' or 'Order ID' to snake_case."""
    cleaned = re.sub(r"[^0-9a-zA-Z]+", "_", name.strip()).strip("_")
    return cleaned.lower()


def clean_sales_data(
    df: pd.DataFrame,
    start_date: str | None = None,
    end_date: str | None = None,
) -> tuple[pd.DataFrame, dict]:
    """Clean, validate, and standardize raw retail sales data.

    Steps performed:
        1. Normalize column names to ``snake_case``.
        2. Strip leading/trailing whitespace from string columns.
        3. Parse ``order_date`` and ``ship_date`` and drop rows with invalid dates.
        4. Coerce numeric fields (``sales``, ``quantity``, ``discount``, ``profit``).
        5. Standardize ``postal_code`` as a 5-character string (filling missing with ``"00000"``).
        6. Drop rows with missing critical identifiers or metrics.
        7. Remove exact duplicate rows and duplicate ``(order_id, product_id, sales, quantity)`` lines.
        8. Filter business-rule violations (``quantity <= 0``, ``sales <= 0``,
           ``discount < 0`` or ``discount >= 1``, ``ship_date < order_date``).
        9. Apply optional inclusive date-range filter on ``order_date``.
       10. Flag statistical outliers on ``sales`` using the IQR method (retained with flag).

    Args:
        df: Raw sales DataFrame.
        start_date: Optional ISO date string (``YYYY-MM-DD``) lower bound.
        end_date: Optional ISO date string (``YYYY-MM-DD``) upper bound.

    Returns:
        Tuple of ``(cleaned_df, audit_stats)``.
    """
    if df.empty:
        raise ValueError("Input DataFrame to clean_sales_data is empty.")

    work = df.copy()
    work.columns = [_to_snake_case(col) for col in work.columns]

    audit: dict = {
        "raw_rows": int(len(work)),
        "dropped_invalid_dates": 0,
        "dropped_missing_critical": 0,
        "dropped_exact_duplicates": 0,
        "dropped_business_key_duplicates": 0,
        "dropped_invalid_quantity": 0,
        "dropped_invalid_sales": 0,
        "dropped_invalid_discount": 0,
        "dropped_invalid_ship_date": 0,
        "dropped_date_filter": 0,
        "flagged_sales_outliers": 0,
    }

    # Trim whitespace on object/string columns
    for col in work.select_dtypes(include=["object", "string"]).columns:
        work[col] = work[col].astype("string").str.strip()

    # Standardize postal_code
    if "postal_code" in work.columns:
        work["postal_code"] = (
            work["postal_code"]
            .fillna("00000")
            .str.replace(r"\.0$", "", regex=True)
            .str.zfill(5)
        )

    # Parse dates
    work["order_date"] = pd.to_datetime(work["order_date"], errors="coerce")
    work["ship_date"] = pd.to_datetime(work["ship_date"], errors="coerce")
    invalid_date_mask = work["order_date"].isna() | work["ship_date"].isna()
    audit["dropped_invalid_dates"] = int(invalid_date_mask.sum())
    work = work.loc[~invalid_date_mask].copy()

    # Coerce numeric columns
    for num_col in ("sales", "quantity", "discount", "profit"):
        work[num_col] = pd.to_numeric(work[num_col], errors="coerce")

    critical_cols = [
        "order_id",
        "customer_id",
        "product_id",
        "category",
        "region",
        "sales",
        "quantity",
        "discount",
        "profit",
    ]
    missing_critical_mask = work[critical_cols].isna().any(axis=1)
    audit["dropped_missing_critical"] = int(missing_critical_mask.sum())
    work = work.loc[~missing_critical_mask].copy()

    # Drop exact duplicates (excluding row_id if present so true duplicates are caught)
    dedup_subset = [c for c in work.columns if c != "row_id"]
    before_exact = len(work)
    work = work.drop_duplicates(subset=dedup_subset, keep="first").copy()
    audit["dropped_exact_duplicates"] = int(before_exact - len(work))

    # Drop duplicate order-product-quantity-sales lines if any remain
    before_biz = len(work)
    work = work.drop_duplicates(
        subset=["order_id", "product_id", "quantity", "sales"], keep="first"
    ).copy()
    audit["dropped_business_key_duplicates"] = int(before_biz - len(work))

    # Business rule validations
    invalid_qty = work["quantity"] <= 0
    audit["dropped_invalid_quantity"] = int(invalid_qty.sum())
    work = work.loc[~invalid_qty].copy()

    invalid_sales = work["sales"] <= 0
    audit["dropped_invalid_sales"] = int(invalid_sales.sum())
    work = work.loc[~invalid_sales].copy()

    invalid_discount = (work["discount"] < 0) | (work["discount"] >= 1)
    audit["dropped_invalid_discount"] = int(invalid_discount.sum())
    work = work.loc[~invalid_discount].copy()

    invalid_ship = work["ship_date"] < work["order_date"]
    audit["dropped_invalid_ship_date"] = int(invalid_ship.sum())
    work = work.loc[~invalid_ship].copy()

    # Optional configurable date range filter
    if start_date:
        start_ts = pd.to_datetime(start_date)
        mask = work["order_date"] >= start_ts
        audit["dropped_date_filter"] += int((~mask).sum())
        work = work.loc[mask].copy()
    if end_date:
        end_ts = pd.to_datetime(end_date)
        mask = work["order_date"] <= end_ts
        audit["dropped_date_filter"] += int((~mask).sum())
        work = work.loc[mask].copy()

    # Enforce clean types
    work["quantity"] = work["quantity"].astype(int)
    work["sales"] = work["sales"].astype(float).round(4)
    work["discount"] = work["discount"].astype(float).round(4)
    work["profit"] = work["profit"].astype(float).round(4)

    # Outlier detection (IQR on sales) - flag rather than drop valid B2B high-value orders
    q1 = work["sales"].quantile(0.25)
    q3 = work["sales"].quantile(0.75)
    iqr = q3 - q1
    upper_bound = q3 + 1.5 * iqr
    work["is_sales_outlier"] = work["sales"] > upper_bound
    audit["sales_iqr_upper_bound"] = round(float(upper_bound), 2)
    audit["flagged_sales_outliers"] = int(work["is_sales_outlier"].sum())

    # Assign deterministic surrogate line_id
    work = work.sort_values(["order_date", "order_id", "product_id"]).reset_index(
        drop=True
    )
    work["line_id"] = np.arange(1, len(work) + 1)

    audit["clean_rows"] = int(len(work))
    audit["rows_removed_total"] = int(audit["raw_rows"] - audit["clean_rows"])
    audit["retention_rate_pct"] = round(
        (audit["clean_rows"] / audit["raw_rows"]) * 100.0, 2
    )

    logger.info(
        "Cleaning complete: %d -> %d rows (%.2f%% retained, %d outliers flagged).",
        audit["raw_rows"],
        audit["clean_rows"],
        audit["retention_rate_pct"],
        audit["flagged_sales_outliers"],
    )
    return work, audit
