"""Feature engineering for retail sales analytics."""

import numpy as np
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add derived financial, operational, and calendar features.

    Derived columns:
        - ``gross_sales``: Pre-discount revenue ``sales / (1 - discount)``.
        - ``unit_price``: Derived unit list price ``gross_sales / quantity``.
        - ``discount_amount``: Dollar discount given ``gross_sales - sales``.
        - ``profit_margin_pct``: ``(profit / sales) * 100``.
        - ``shipping_days``: Days between ``order_date`` and ``ship_date``.
        - ``order_year``, ``order_quarter``, ``order_month``, ``order_month_name``,
          ``order_year_month``, ``order_day_of_week``.
        - ``is_profitable``: Boolean indicator ``profit > 0``.

    Args:
        df: Cleaned sales DataFrame.

    Returns:
        DataFrame enriched with engineered features.
    """
    if df.empty:
        raise ValueError("Cannot engineer features on an empty DataFrame.")

    out = df.copy()

    out["gross_sales"] = (out["sales"] / (1.0 - out["discount"])).round(4)
    out["unit_price"] = (out["gross_sales"] / out["quantity"]).round(4)
    out["discount_amount"] = (out["gross_sales"] - out["sales"]).round(4)
    out["profit_margin_pct"] = np.where(
        out["sales"] > 0, (out["profit"] / out["sales"]) * 100.0, 0.0
    ).round(2)

    out["shipping_days"] = (out["ship_date"] - out["order_date"]).dt.days.astype(int)
    out["order_year"] = out["order_date"].dt.year.astype(int)
    out["order_quarter"] = out["order_date"].dt.quarter.astype(int)
    out["order_month"] = out["order_date"].dt.month.astype(int)
    out["order_month_name"] = out["order_date"].dt.strftime("%b")
    out["order_year_month"] = out["order_date"].dt.strftime("%Y-%m")
    out["order_day_of_week"] = out["order_date"].dt.day_name()
    out["is_profitable"] = out["profit"] > 0

    logger.info("Engineered 12 analytical and calendar features.")
    return out
