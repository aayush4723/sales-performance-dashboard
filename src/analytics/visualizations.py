"""Publication-quality Matplotlib and Seaborn charts for retail sales analytics."""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd
import seaborn as sns

from src.utils.logger import get_logger

logger = get_logger(__name__)

PALETTE = {
    "primary": "#1F4E78",
    "secondary": "#2E75B6",
    "accent": "#ED7D31",
    "positive": "#2E8B57",
    "negative": "#C0392B",
    "muted": "#7F8C8D",
}


def _configure_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.bbox": "tight",
            "axes.titleweight": "bold",
            "axes.titlesize": 13,
            "axes.labelsize": 10,
        }
    )


def generate_all_charts(
    df: pd.DataFrame,
    monthly: pd.DataFrame,
    regions: pd.DataFrame,
    categories: pd.DataFrame,
    subcategories: pd.DataFrame,
    top_products: pd.DataFrame,
    segments: pd.DataFrame,
    figures_dir: Path | str,
) -> list[Path]:
    """Generate and save all analytical PNG charts to ``figures_dir``."""
    _configure_style()
    out_dir = Path(figures_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    saved_paths: list[Path] = []

    # 1. Monthly Revenue & Profit Trend
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(
        monthly["order_year_month"],
        monthly["revenue"],
        marker="o",
        linewidth=2.2,
        color=PALETTE["primary"],
        label="Net Revenue ($)",
    )
    ax.plot(
        monthly["order_year_month"],
        monthly["profit"],
        marker="s",
        linewidth=1.8,
        color=PALETTE["positive"],
        label="Profit ($)",
    )
    step = max(1, len(monthly) // 12)
    ax.set_xticks(range(0, len(monthly), step))
    ax.set_xticklabels(monthly["order_year_month"].iloc[::step], rotation=45, ha="right")
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax.set_title("Monthly Revenue and Profit Trend")
    ax.set_xlabel("Order Month")
    ax.set_ylabel("Amount (USD)")
    ax.legend()
    p1 = out_dir / "01_monthly_revenue_profit_trend.png"
    fig.savefig(p1)
    plt.close(fig)
    saved_paths.append(p1)

    # 2. Regional Performance
    fig, ax = plt.subplots(figsize=(9, 5))
    reg_sorted = regions.sort_values("revenue", ascending=True)
    bars = ax.barh(reg_sorted["region"], reg_sorted["revenue"], color=PALETTE["secondary"])
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax.set_title("Net Revenue by Region")
    ax.set_xlabel("Net Revenue (USD)")
    for bar, share in zip(bars, reg_sorted["revenue_share_pct"]):
        ax.text(
            bar.get_width() * 1.01,
            bar.get_y() + bar.get_height() / 2,
            f"${bar.get_width():,.0f} ({share:.1f}%)",
            va="center",
            fontsize=9,
        )
    ax.set_xlim(0, reg_sorted["revenue"].max() * 1.25)
    p2 = out_dir / "02_regional_performance.png"
    fig.savefig(p2)
    plt.close(fig)
    saved_paths.append(p2)

    # 3. Category & Sub-Category Performance
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    sns.barplot(
        data=categories,
        x="category",
        y="revenue",
        ax=axes[0],
        color=PALETTE["primary"],
    )
    axes[0].yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    axes[0].set_title("Revenue by Category")
    axes[0].set_xlabel("Category")
    axes[0].set_ylabel("Net Revenue (USD)")

    sub_sorted = subcategories.sort_values("profit", ascending=True)
    colors = [
        PALETTE["negative"] if p < 0 else PALETTE["positive"]
        for p in sub_sorted["profit"]
    ]
    axes[1].barh(sub_sorted["sub_category"], sub_sorted["profit"], color=colors)
    axes[1].xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    axes[1].axvline(0, color="#333333", linewidth=0.8)
    axes[1].set_title("Profit by Sub-Category (Red = Loss-Making)")
    axes[1].set_xlabel("Total Profit (USD)")
    fig.tight_layout()
    p3 = out_dir / "03_category_subcategory_performance.png"
    fig.savefig(p3)
    plt.close(fig)
    saved_paths.append(p3)

    # 4. Top 10 Products by Revenue
    fig, ax = plt.subplots(figsize=(10, 5.5))
    tp_sorted = top_products.sort_values("revenue", ascending=True).copy()
    tp_sorted["short_name"] = tp_sorted["product_name"].str.slice(0, 42)
    ax.barh(tp_sorted["short_name"], tp_sorted["revenue"], color=PALETTE["accent"])
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax.set_title("Top 10 Products by Net Revenue")
    ax.set_xlabel("Net Revenue (USD)")
    p4 = out_dir / "04_top10_products.png"
    fig.savefig(p4)
    plt.close(fig)
    saved_paths.append(p4)

    # 5. Discount vs Profit Margin Impact
    fig, ax = plt.subplots(figsize=(9, 5))
    sample_df = df.copy()
    sample_df["discount_band"] = pd.cut(
        sample_df["discount"],
        bins=[-0.01, 0.0, 0.15, 0.30, 0.50, 1.0],
        labels=["0%", "1-15%", "16-30%", "31-50%", ">50%"],
    )
    disc_summary = (
        sample_df.groupby("discount_band", observed=False)["profit_margin_pct"]
        .mean()
        .reset_index()
    )
    bar_colors = [
        PALETTE["positive"] if m >= 0 else PALETTE["negative"]
        for m in disc_summary["profit_margin_pct"]
    ]
    ax.bar(
        disc_summary["discount_band"].astype(str),
        disc_summary["profit_margin_pct"],
        color=bar_colors,
    )
    ax.axhline(0, color="#333333", linewidth=0.9)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax.set_title("Average Profit Margin by Discount Band")
    ax.set_xlabel("Discount Band")
    ax.set_ylabel("Mean Profit Margin (%)")
    p5 = out_dir / "05_discount_vs_profit_margin.png"
    fig.savefig(p5)
    plt.close(fig)
    saved_paths.append(p5)

    # 6. Customer Segment Contribution
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(segments["segment"], segments["revenue"], color=PALETTE["primary"], width=0.5)
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax.set_title("Revenue Contribution by Customer Segment")
    ax.set_xlabel("Customer Segment")
    ax.set_ylabel("Net Revenue (USD)")
    for idx, row in segments.iterrows():
        ax.text(
            idx,
            row["revenue"] * 1.01,
            f"{row['revenue_share_pct']:.1f}%",
            ha="center",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_ylim(0, segments["revenue"].max() * 1.15)
    p6 = out_dir / "06_customer_segment_contribution.png"
    fig.savefig(p6)
    plt.close(fig)
    saved_paths.append(p6)

    logger.info("Generated %d analytical charts in %s", len(saved_paths), out_dir)
    return saved_paths
