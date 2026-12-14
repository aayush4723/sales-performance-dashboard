"""Core retail KPI calculations, trend analysis, and business aggregations."""

import numpy as np
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


def compute_executive_kpis(df: pd.DataFrame) -> dict:
    """Compute top-level executive KPIs from cleaned sales transactions."""
    total_revenue = float(df["sales"].sum())
    total_gross_sales = float(df["gross_sales"].sum())
    total_profit = float(df["profit"].sum())
    total_orders = int(df["order_id"].nunique())
    total_quantity = int(df["quantity"].sum())
    unique_customers = int(df["customer_id"].nunique())
    unique_products = int(df["product_id"].nunique())

    aov = total_revenue / total_orders if total_orders > 0 else 0.0
    profit_margin_pct = (total_profit / total_revenue * 100.0) if total_revenue > 0 else 0.0
    avg_discount_pct = float(df["discount"].mean() * 100.0)

    return {
        "total_revenue": round(total_revenue, 2),
        "total_gross_sales": round(total_gross_sales, 2),
        "total_profit": round(total_profit, 2),
        "profit_margin_pct": round(profit_margin_pct, 2),
        "total_orders": total_orders,
        "total_line_items": int(len(df)),
        "total_quantity": total_quantity,
        "average_order_value": round(aov, 2),
        "unique_customers": unique_customers,
        "unique_products": unique_products,
        "avg_discount_pct": round(avg_discount_pct, 2),
    }


def compute_monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Compute monthly revenue, profit, orders, and MoM growth percentage."""
    monthly = (
        df.groupby(["order_year", "order_month", "order_year_month"], as_index=False)
        .agg(
            revenue=("sales", "sum"),
            profit=("profit", "sum"),
            orders=("order_id", "nunique"),
            quantity=("quantity", "sum"),
        )
        .sort_values(["order_year", "order_month"])
        .reset_index(drop=True)
    )
    monthly["revenue"] = monthly["revenue"].round(2)
    monthly["profit"] = monthly["profit"].round(2)
    monthly["mom_growth_pct"] = (monthly["revenue"].pct_change() * 100.0).round(2)
    monthly["aov"] = (monthly["revenue"] / monthly["orders"]).round(2)
    return monthly


def compute_quarterly_yoy(df: pd.DataFrame) -> pd.DataFrame:
    """Compute quarterly revenue and Year-over-Year (YoY) growth percentage."""
    quarterly = (
        df.groupby(["order_year", "order_quarter"], as_index=False)
        .agg(
            revenue=("sales", "sum"),
            profit=("profit", "sum"),
            orders=("order_id", "nunique"),
        )
        .sort_values(["order_year", "order_quarter"])
        .reset_index(drop=True)
    )
    quarterly["revenue"] = quarterly["revenue"].round(2)
    quarterly["profit"] = quarterly["profit"].round(2)
    quarterly["prev_year_revenue"] = quarterly.groupby("order_quarter")[
        "revenue"
    ].shift(1)
    quarterly["yoy_growth_pct"] = np.where(
        quarterly["prev_year_revenue"] > 0,
        ((quarterly["revenue"] - quarterly["prev_year_revenue"]) / quarterly["prev_year_revenue"])
        * 100.0,
        np.nan,
    ).round(2)
    return quarterly


def compute_regional_performance(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute region-level and top-15 city-level sales rankings."""
    total_rev = float(df["sales"].sum())
    regions = (
        df.groupby("region", as_index=False)
        .agg(
            revenue=("sales", "sum"),
            profit=("profit", "sum"),
            orders=("order_id", "nunique"),
            customers=("customer_id", "nunique"),
            quantity=("quantity", "sum"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    regions["revenue"] = regions["revenue"].round(2)
    regions["profit"] = regions["profit"].round(2)
    regions["profit_margin_pct"] = (regions["profit"] / regions["revenue"] * 100.0).round(2)
    regions["revenue_share_pct"] = (regions["revenue"] / total_rev * 100.0).round(2)
    regions["revenue_rank"] = regions["revenue"].rank(ascending=False, method="dense").astype(int)

    cities = (
        df.groupby(["city", "state", "region"], as_index=False)
        .agg(
            revenue=("sales", "sum"),
            profit=("profit", "sum"),
            orders=("order_id", "nunique"),
        )
        .sort_values("revenue", ascending=False)
        .head(15)
        .reset_index(drop=True)
    )
    cities["revenue"] = cities["revenue"].round(2)
    cities["profit"] = cities["profit"].round(2)
    cities["profit_margin_pct"] = (cities["profit"] / cities["revenue"] * 100.0).round(2)
    return regions, cities


def compute_category_performance(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute category and sub-category revenue, profit, margin, and discount stats."""
    total_rev = float(df["sales"].sum())
    categories = (
        df.groupby("category", as_index=False)
        .agg(
            revenue=("sales", "sum"),
            profit=("profit", "sum"),
            orders=("order_id", "nunique"),
            quantity=("quantity", "sum"),
            avg_discount_pct=("discount", lambda s: s.mean() * 100.0),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    categories["revenue"] = categories["revenue"].round(2)
    categories["profit"] = categories["profit"].round(2)
    categories["avg_discount_pct"] = categories["avg_discount_pct"].round(2)
    categories["profit_margin_pct"] = (
        categories["profit"] / categories["revenue"] * 100.0
    ).round(2)
    categories["revenue_share_pct"] = (categories["revenue"] / total_rev * 100.0).round(2)

    subcategories = (
        df.groupby(["category", "sub_category"], as_index=False)
        .agg(
            revenue=("sales", "sum"),
            profit=("profit", "sum"),
            quantity=("quantity", "sum"),
            avg_discount_pct=("discount", lambda s: s.mean() * 100.0),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    subcategories["revenue"] = subcategories["revenue"].round(2)
    subcategories["profit"] = subcategories["profit"].round(2)
    subcategories["avg_discount_pct"] = subcategories["avg_discount_pct"].round(2)
    subcategories["profit_margin_pct"] = (
        subcategories["profit"] / subcategories["revenue"] * 100.0
    ).round(2)
    return categories, subcategories


def compute_product_performance(
    df: pd.DataFrame, top_n: int = 10
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Identify top-N products by revenue and declining products (latest vs prior year)."""
    top_products = (
        df.groupby(["product_id", "product_name", "category", "sub_category"], as_index=False)
        .agg(
            revenue=("sales", "sum"),
            profit=("profit", "sum"),
            quantity=("quantity", "sum"),
            orders=("order_id", "nunique"),
        )
        .sort_values("revenue", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )
    top_products["revenue"] = top_products["revenue"].round(2)
    top_products["profit"] = top_products["profit"].round(2)
    top_products["profit_margin_pct"] = (
        top_products["profit"] / top_products["revenue"] * 100.0
    ).round(2)

    years = sorted(df["order_year"].unique())
    if len(years) >= 2:
        prev_yr, curr_yr = years[-2], years[-1]
        yearly_prod = (
            df[df["order_year"].isin([prev_yr, curr_yr])]
            .groupby(["product_id", "product_name", "category", "order_year"], as_index=False)["sales"]
            .sum()
            .pivot(index=["product_id", "product_name", "category"], columns="order_year", values="sales")
            .fillna(0.0)
            .reset_index()
        )
        yearly_prod["prev_year_revenue"] = yearly_prod.get(prev_yr, 0.0).round(2)
        yearly_prod["curr_year_revenue"] = yearly_prod.get(curr_yr, 0.0).round(2)
        yearly_prod["revenue_change"] = (
            yearly_prod["curr_year_revenue"] - yearly_prod["prev_year_revenue"]
        ).round(2)
        declining = (
            yearly_prod[
                (yearly_prod["prev_year_revenue"] >= 500.0)
                & (yearly_prod["revenue_change"] < 0)
            ]
            .sort_values("revenue_change", ascending=True)
            .head(top_n)
            .reset_index(drop=True)
        )
        declining = declining[
            [
                "product_id",
                "product_name",
                "category",
                "prev_year_revenue",
                "curr_year_revenue",
                "revenue_change",
            ]
        ]
    else:
        declining = pd.DataFrame(
            columns=[
                "product_id",
                "product_name",
                "category",
                "prev_year_revenue",
                "curr_year_revenue",
                "revenue_change",
            ]
        )

    return top_products, declining


def compute_customer_insights(df: pd.DataFrame, top_n: int = 10) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compute segment contribution and top-N customers with cumulative Pareto share."""
    total_rev = float(df["sales"].sum())
    segments = (
        df.groupby("segment", as_index=False)
        .agg(
            revenue=("sales", "sum"),
            profit=("profit", "sum"),
            orders=("order_id", "nunique"),
            customers=("customer_id", "nunique"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    segments["revenue"] = segments["revenue"].round(2)
    segments["profit"] = segments["profit"].round(2)
    segments["revenue_share_pct"] = (segments["revenue"] / total_rev * 100.0).round(2)
    segments["aov"] = (segments["revenue"] / segments["orders"]).round(2)

    customers = (
        df.groupby(["customer_id", "customer_name", "segment"], as_index=False)
        .agg(
            revenue=("sales", "sum"),
            profit=("profit", "sum"),
            orders=("order_id", "nunique"),
            quantity=("quantity", "sum"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    customers["revenue"] = customers["revenue"].round(2)
    customers["profit"] = customers["profit"].round(2)
    customers["revenue_share_pct"] = (customers["revenue"] / total_rev * 100.0).round(2)
    customers["cumulative_share_pct"] = customers["revenue_share_pct"].cumsum().round(2)

    return segments, customers.head(top_n)
