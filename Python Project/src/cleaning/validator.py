"""Automated data quality validation and reporting."""

import json
from pathlib import Path
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


def generate_data_quality_report(
    raw_profile: dict,
    clean_df: pd.DataFrame,
    audit_stats: dict,
    output_dir: Path | str,
) -> tuple[Path, Path]:
    """Write automated data quality reports in Markdown and JSON formats.

    Args:
        raw_profile: Profile dictionary from ``profile_dataset``.
        clean_df: Cleaned & feature-engineered DataFrame.
        audit_stats: Cleaning audit dictionary from ``clean_sales_data``.
        output_dir: Directory to save ``data_quality_report.md`` and ``.json``.

    Returns:
        Tuple of ``(markdown_path, json_path)``.
    """
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    clean_missing = {
        col: int(clean_df[col].isna().sum())
        for col in clean_df.columns
        if clean_df[col].isna().sum() > 0
    }

    summary_payload = {
        "raw_profile": raw_profile,
        "cleaning_audit": audit_stats,
        "cleaned_dataset": {
            "row_count": int(len(clean_df)),
            "column_count": int(clean_df.shape[1]),
            "remaining_missing_values": clean_missing,
            "date_range": {
                "min_order_date": str(clean_df["order_date"].min().date()),
                "max_order_date": str(clean_df["order_date"].max().date()),
            },
            "total_sales": round(float(clean_df["sales"].sum()), 2),
            "total_profit": round(float(clean_df["profit"].sum()), 2),
            "total_quantity": int(clean_df["quantity"].sum()),
            "unique_orders": int(clean_df["order_id"].nunique()),
            "unique_customers": int(clean_df["customer_id"].nunique()),
            "unique_products": int(clean_df["product_id"].nunique()),
        },
    }

    json_path = out_dir / "data_quality_report.json"
    json_path.write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")

    md_lines = [
        "# Automated Data Quality Report",
        "",
        "## 1. Ingestion & Volume Summary",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
        f"| Raw Row Count | {audit_stats['raw_rows']:,} |",
        f"| Clean Row Count | {audit_stats['clean_rows']:,} |",
        f"| Rows Removed | {audit_stats['rows_removed_total']:,} |",
        f"| Retention Rate | {audit_stats['retention_rate_pct']:.2f}% |",
        f"| Raw Columns | {raw_profile['column_count']} |",
        f"| Enriched Columns | {clean_df.shape[1]} |",
        "",
        "## 2. Cleaning & Anomaly Audit",
        "",
        "| Check | Rows Affected |",
        "| --- | ---: |",
        f"| Invalid / Unparseable Dates | {audit_stats['dropped_invalid_dates']:,} |",
        f"| Missing Critical Fields | {audit_stats['dropped_missing_critical']:,} |",
        f"| Exact Duplicate Rows | {audit_stats['dropped_exact_duplicates']:,} |",
        f"| Duplicate Order-Product Lines | {audit_stats['dropped_business_key_duplicates']:,} |",
        f"| Invalid Quantity (<= 0) | {audit_stats['dropped_invalid_quantity']:,} |",
        f"| Invalid Sales (<= 0) | {audit_stats['dropped_invalid_sales']:,} |",
        f"| Invalid Discount (<0 or >=1) | {audit_stats['dropped_invalid_discount']:,} |",
        f"| Ship Date < Order Date | {audit_stats['dropped_invalid_ship_date']:,} |",
        f"| Date Filter Exclusions | {audit_stats['dropped_date_filter']:,} |",
        f"| Sales Outliers Flagged (IQR > ${audit_stats['sales_iqr_upper_bound']:,.2f}) | {audit_stats['flagged_sales_outliers']:,} |",
        "",
        "## 3. Post-Cleaning Integrity Checks",
        "",
        f"- **Remaining Null Values**: {len(clean_missing)} columns with nulls",
        f"- **Order Date Coverage**: `{summary_payload['cleaned_dataset']['date_range']['min_order_date']}` to `{summary_payload['cleaned_dataset']['date_range']['max_order_date']}`",
        f"- **Unique Orders**: {summary_payload['cleaned_dataset']['unique_orders']:,}",
        f"- **Unique Customers**: {summary_payload['cleaned_dataset']['unique_customers']:,}",
        f"- **Unique Products**: {summary_payload['cleaned_dataset']['unique_products']:,}",
        f"- **Total Net Revenue**: ${summary_payload['cleaned_dataset']['total_sales']:,.2f}",
        f"- **Total Profit**: ${summary_payload['cleaned_dataset']['total_profit']:,.2f}",
        "",
    ]

    md_path = out_dir / "data_quality_report.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    logger.info("Saved data quality reports to %s and %s", md_path, json_path)
    return md_path, json_path
