"""End-to-end ETL and analytics orchestrator for the Sales Performance Dashboard."""

import argparse
import json
from pathlib import Path

from src.analytics.metrics import (
    compute_category_performance,
    compute_customer_insights,
    compute_executive_kpis,
    compute_monthly_trends,
    compute_product_performance,
    compute_quarterly_yoy,
    compute_regional_performance,
)
from src.analytics.visualizations import generate_all_charts
from src.cleaning.cleaner import clean_sales_data
from src.cleaning.features import engineer_features
from src.cleaning.validator import generate_data_quality_report
from src.database.oracle_loader import load_to_oracle
from src.database.schema_builder import build_normalized_tables, export_processed_csvs
from src.database.sqlite_verifier import load_to_sqlite_and_reconcile
from src.ingestion.loader import load_raw_sales, profile_dataset
from src.utils.config import load_config
from src.utils.logger import get_logger


def run_pipeline(
    load_oracle: bool = False,
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict:
    """Execute the complete retail analytics ETL pipeline."""
    config = load_config()
    logger = get_logger("src.main", log_level=config.log_level, log_file=config.log_file_path)

    effective_start = start_date or config.filter_start_date
    effective_end = end_date or config.filter_end_date

    logger.info("Starting Sales Performance ETL Pipeline...")
    raw_df = load_raw_sales(config.raw_data_path)
    raw_profile = profile_dataset(raw_df)

    clean_df, audit_stats = clean_sales_data(
        raw_df, start_date=effective_start, end_date=effective_end
    )
    enriched_df = engineer_features(clean_df)

    # Normalize & export processed tables
    tables = build_normalized_tables(enriched_df)
    exported_files = export_processed_csvs(enriched_df, tables, config.processed_data_dir)

    # Data quality report
    dq_md, dq_json = generate_data_quality_report(
        raw_profile, enriched_df, audit_stats, config.report_output_dir
    )

    # Analytics computations
    kpis = compute_executive_kpis(enriched_df)
    monthly = compute_monthly_trends(enriched_df)
    quarterly = compute_quarterly_yoy(enriched_df)
    regions, top_cities = compute_regional_performance(enriched_df)
    categories, subcategories = compute_category_performance(enriched_df)
    top_products, declining_products = compute_product_performance(enriched_df, top_n=10)
    segments, top_customers = compute_customer_insights(enriched_df, top_n=10)

    # Save analytical tables
    tables_dir = config.report_output_dir / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)
    monthly.to_csv(tables_dir / "monthly_trends.csv", index=False)
    quarterly.to_csv(tables_dir / "quarterly_yoy.csv", index=False)
    regions.to_csv(tables_dir / "regional_performance.csv", index=False)
    top_cities.to_csv(tables_dir / "top_15_cities.csv", index=False)
    categories.to_csv(tables_dir / "category_performance.csv", index=False)
    subcategories.to_csv(tables_dir / "subcategory_performance.csv", index=False)
    top_products.to_csv(tables_dir / "top_10_products.csv", index=False)
    declining_products.to_csv(tables_dir / "declining_products.csv", index=False)
    segments.to_csv(tables_dir / "segment_performance.csv", index=False)
    top_customers.to_csv(tables_dir / "top_10_customers.csv", index=False)

    # Generate charts
    chart_paths = generate_all_charts(
        enriched_df,
        monthly,
        regions,
        categories,
        subcategories,
        top_products,
        segments,
        config.report_output_dir / "figures",
    )

    # Local SQLite mirror & SQL reconciliation
    sqlite_reconcile = load_to_sqlite_and_reconcile(
        tables, config.processed_data_dir / "retail_sales_mirror.sqlite"
    )

    oracle_counts = None
    if load_oracle:
        oracle_counts = load_to_oracle(tables, config)

    summary = {
        "kpis": kpis,
        "audit": audit_stats,
        "sqlite_reconciliation": sqlite_reconcile,
        "oracle_load_counts": oracle_counts,
        "exported_csvs": {k: str(v) for k, v in exported_files.items()},
        "data_quality_reports": [str(dq_md), str(dq_json)],
        "charts": [str(p) for p in chart_paths],
    }

    summary_path = config.report_output_dir / "analytics_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    logger.info("Pipeline completed successfully. Summary saved to %s", summary_path)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Sales Performance ETL Pipeline")
    parser.add_argument(
        "--load-oracle",
        action="store_true",
        help="Also load normalized tables into Oracle Database (requires .env credentials).",
    )
    parser.add_argument("--start-date", type=str, default=None, help="Filter start date (YYYY-MM-DD)")
    parser.add_argument("--end-date", type=str, default=None, help="Filter end date (YYYY-MM-DD)")
    args = parser.parse_args()
    run_pipeline(load_oracle=args.load_oracle, start_date=args.start_date, end_date=args.end_date)


if __name__ == "__main__":
    main()
