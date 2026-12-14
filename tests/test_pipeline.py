"""Comprehensive unit, edge-case, and reconciliation tests (12 test cases)."""

from pathlib import Path
import pandas as pd
import pytest

from src.analytics.metrics import compute_executive_kpis
from src.cleaning.cleaner import clean_sales_data
from src.cleaning.features import engineer_features
from src.database.schema_builder import build_normalized_tables
from src.database.sqlite_verifier import load_to_sqlite_and_reconcile
from src.ingestion.loader import DataIngestionError, load_raw_sales
from src.utils.config import load_config


def _make_sample_raw_df() -> pd.DataFrame:
    """Create a deterministic synthetic raw DataFrame for unit & edge-case tests."""
    return pd.DataFrame(
        [
            {
                "Row ID": 1,
                "Order ID": "ORD-1001",
                "Order Date": "2024-01-10",
                "Ship Date": "2024-01-13",
                "Ship Mode": "Second Class",
                "Customer ID": "C-001",
                "Customer Name": "Alice Smith",
                "Segment": "Consumer",
                "Country": "United States",
                "City": "Seattle",
                "State": "Washington",
                "Postal Code": "98101",
                "Region": "West",
                "Product ID": "P-001",
                "Category": "Technology",
                "Sub-Category": "Phones",
                "Product Name": "Smartphone X",
                "Sales": 800.0,
                "Quantity": 2,
                "Discount": 0.2,
                "Profit": 160.0,
            },
            {
                "Row ID": 2,
                "Order ID": "ORD-1002",
                "Order Date": "2024-02-05",
                "Ship Date": "2024-02-07",
                "Ship Mode": "Standard Class",
                "Customer ID": "C-002",
                "Customer Name": "Bob Jones",
                "Segment": "Corporate",
                "Country": "United States",
                "City": "Austin",
                "State": "Texas",
                "Postal Code": "73301",
                "Region": "Central",
                "Product ID": "P-002",
                "Category": "Furniture",
                "Sub-Category": "Chairs",
                "Product Name": "Office Chair",
                "Sales": 200.0,
                "Quantity": 1,
                "Discount": 0.0,
                "Profit": 50.0,
            },
        ]
    )


def test_01_load_raw_sales_missing_file(tmp_path: Path) -> None:
    """TC-01: Missing raw file raises DataIngestionError."""
    with pytest.raises(DataIngestionError, match="not found"):
        load_raw_sales(tmp_path / "nonexistent.csv")


def test_02_load_raw_sales_missing_required_columns(tmp_path: Path) -> None:
    """TC-02: CSV missing required schema columns raises DataIngestionError."""
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("Order ID,Sales\n1,100\n", encoding="utf-8")
    with pytest.raises(DataIngestionError, match="Missing required columns"):
        load_raw_sales(bad_csv)


def test_03_missing_critical_values_dropped() -> None:
    """TC-03: Rows with missing critical fields (e.g., Customer ID or Sales) are dropped."""
    df = _make_sample_raw_df()
    bad_row = df.iloc[0].copy()
    bad_row["Customer ID"] = None
    df = pd.concat([df, pd.DataFrame([bad_row])], ignore_index=True)

    clean_df, audit = clean_sales_data(df)
    assert len(clean_df) == 2
    assert audit["dropped_missing_critical"] == 1


def test_04_duplicate_rows_removed() -> None:
    """TC-04: Exact duplicate rows (ignoring Row ID) are removed."""
    df = _make_sample_raw_df()
    dup = df.iloc[0].copy()
    dup["Row ID"] = 999
    df = pd.concat([df, pd.DataFrame([dup])], ignore_index=True)

    clean_df, audit = clean_sales_data(df)
    assert len(clean_df) == 2
    assert audit["dropped_exact_duplicates"] == 1


def test_05_invalid_dates_and_ship_before_order_dropped() -> None:
    """TC-05: Unparseable dates and ship_date < order_date are dropped."""
    df = _make_sample_raw_df()
    bad_date = df.iloc[0].copy()
    bad_date["Order ID"] = "ORD-BAD1"
    bad_date["Order Date"] = "not-a-date"

    ship_before = df.iloc[0].copy()
    ship_before["Order ID"] = "ORD-BAD2"
    ship_before["Order Date"] = "2024-05-10"
    ship_before["Ship Date"] = "2024-05-05"

    df = pd.concat([df, pd.DataFrame([bad_date, ship_before])], ignore_index=True)
    clean_df, audit = clean_sales_data(df)
    assert len(clean_df) == 2
    assert audit["dropped_invalid_dates"] == 1
    assert audit["dropped_invalid_ship_date"] == 1


def test_06_negative_sales_and_zero_quantity_dropped() -> None:
    """TC-06: Records with sales <= 0 or quantity <= 0 are rejected."""
    df = _make_sample_raw_df()
    neg_sales = df.iloc[0].copy()
    neg_sales["Order ID"] = "ORD-NEG"
    neg_sales["Sales"] = -50.0

    zero_qty = df.iloc[1].copy()
    zero_qty["Order ID"] = "ORD-ZERO"
    zero_qty["Quantity"] = 0

    df = pd.concat([df, pd.DataFrame([neg_sales, zero_qty])], ignore_index=True)
    clean_df, audit = clean_sales_data(df)
    assert len(clean_df) == 2
    assert audit["dropped_invalid_sales"] == 1
    assert audit["dropped_invalid_quantity"] == 1


def test_07_invalid_discount_dropped() -> None:
    """TC-07: Discounts < 0 or >= 1 (100%) are rejected."""
    df = _make_sample_raw_df()
    bad_disc = df.iloc[0].copy()
    bad_disc["Order ID"] = "ORD-DISC"
    bad_disc["Discount"] = 1.0

    df = pd.concat([df, pd.DataFrame([bad_disc])], ignore_index=True)
    clean_df, audit = clean_sales_data(df)
    assert len(clean_df) == 2
    assert audit["dropped_invalid_discount"] == 1


def test_08_outlier_flagging_retains_valid_high_value_orders() -> None:
    """TC-08: High-value sales outliers are flagged without being deleted."""
    rows = []
    for i in range(10):
        r = _make_sample_raw_df().iloc[0].copy()
        r["Order ID"] = f"ORD-{i}"
        r["Sales"] = 100.0 + i
        rows.append(r)
    outlier = _make_sample_raw_df().iloc[0].copy()
    outlier["Order ID"] = "ORD-BIG"
    outlier["Sales"] = 10000.0
    rows.append(outlier)

    clean_df, audit = clean_sales_data(pd.DataFrame(rows))
    assert len(clean_df) == 11
    assert audit["flagged_sales_outliers"] >= 1
    assert bool(clean_df.loc[clean_df["order_id"] == "ORD-BIG", "is_sales_outlier"].iloc[0]) is True


def test_09_configurable_date_range_filter() -> None:
    """TC-09: Start and end date filters restrict order_date inclusively."""
    df = _make_sample_raw_df()
    clean_df, audit = clean_sales_data(df, start_date="2024-02-01", end_date="2024-02-28")
    assert len(clean_df) == 1
    assert clean_df["order_id"].iloc[0] == "ORD-1002"
    assert audit["dropped_date_filter"] == 1


def test_10_feature_engineering_calculations() -> None:
    """TC-10: Derived gross_sales, unit_price, discount_amount, and shipping_days are exact."""
    df = _make_sample_raw_df()
    clean_df, _ = clean_sales_data(df)
    enriched = engineer_features(clean_df)

    row1 = enriched.loc[enriched["order_id"] == "ORD-1001"].iloc[0]
    # Sales=800, Discount=0.2 -> Gross=1000, Qty=2 -> UnitPrice=500, DiscAmt=200
    assert row1["gross_sales"] == pytest.approx(1000.0, abs=1e-4)
    assert row1["unit_price"] == pytest.approx(500.0, abs=1e-4)
    assert row1["discount_amount"] == pytest.approx(200.0, abs=1e-4)
    assert row1["profit_margin_pct"] == pytest.approx(20.0, abs=1e-2)
    assert row1["shipping_days"] == 3


def test_11_kpi_calculations_accuracy() -> None:
    """TC-11: Executive KPIs (Total Revenue, Orders, AOV, Quantity) match manual calculation."""
    df = _make_sample_raw_df()
    clean_df, _ = clean_sales_data(df)
    enriched = engineer_features(clean_df)
    kpis = compute_executive_kpis(enriched)

    assert kpis["total_revenue"] == pytest.approx(1000.0, abs=0.01)
    assert kpis["total_profit"] == pytest.approx(210.0, abs=0.01)
    assert kpis["total_orders"] == 2
    assert kpis["total_quantity"] == 3
    assert kpis["average_order_value"] == pytest.approx(500.0, abs=0.01)


def test_12_end_to_end_python_vs_sql_reconciliation(tmp_path: Path) -> None:
    """TC-12: Full real dataset Python KPIs reconcile 100% with normalized SQLite SQL."""
    config = load_config()
    raw_df = load_raw_sales(config.raw_data_path)
    clean_df, _ = clean_sales_data(raw_df)
    enriched_df = engineer_features(clean_df)

    py_kpis = compute_executive_kpis(enriched_df)
    tables = build_normalized_tables(enriched_df)
    recon = load_to_sqlite_and_reconcile(tables, tmp_path / "test_mirror.sqlite")
    sql_kpis = recon["sql_kpis"]

    assert recon["table_row_counts"]["fact_sales"] == len(enriched_df)
    assert sql_kpis["total_revenue"] == pytest.approx(py_kpis["total_revenue"], abs=0.01)
    assert sql_kpis["total_profit"] == pytest.approx(py_kpis["total_profit"], abs=0.01)
    assert sql_kpis["total_orders"] == py_kpis["total_orders"]
    assert sql_kpis["total_quantity"] == py_kpis["total_quantity"]
    assert sql_kpis["average_order_value"] == pytest.approx(py_kpis["average_order_value"], abs=0.01)
