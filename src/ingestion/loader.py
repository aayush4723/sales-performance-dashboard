"""Dataset ingestion and initial profiling utilities."""

from pathlib import Path
from typing import Iterable
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)

REQUIRED_RAW_COLUMNS = {
    "Order ID",
    "Order Date",
    "Ship Date",
    "Ship Mode",
    "Customer ID",
    "Customer Name",
    "Segment",
    "Country",
    "City",
    "State",
    "Region",
    "Product ID",
    "Category",
    "Sub-Category",
    "Product Name",
    "Sales",
    "Quantity",
    "Discount",
    "Profit",
}


class DataIngestionError(Exception):
    """Raised when raw dataset ingestion or schema validation fails."""


def load_raw_sales(
    file_path: Path | str,
    encoding_candidates: Iterable[str] = ("utf-8", "latin1", "cp1252"),
) -> pd.DataFrame:
    """Load the raw retail sales CSV file with encoding fallback and validation.

    Args:
        file_path: Path to the raw CSV file.
        encoding_candidates: Ordered encodings to attempt when reading CSV.

    Returns:
        Loaded raw ``pd.DataFrame``.

    Raises:
        DataIngestionError: If the file does not exist, is empty, cannot be
            decoded, or is missing required columns.
    """
    path = Path(file_path)
    if not path.exists():
        raise DataIngestionError(f"Raw dataset not found at: {path}")
    if path.stat().st_size == 0:
        raise DataIngestionError(f"Raw dataset is empty: {path}")

    last_error: Exception | None = None
    df: pd.DataFrame | None = None

    for encoding in encoding_candidates:
        try:
            df = pd.read_csv(path, encoding=encoding, dtype={"Postal Code": str})
            logger.info("Loaded raw dataset %s using encoding '%s'", path.name, encoding)
            break
        except UnicodeDecodeError as exc:
            last_error = exc
            logger.warning("Encoding '%s' failed for %s; trying next.", encoding, path.name)

    if df is None:
        raise DataIngestionError(
            f"Unable to decode {path} with encodings {tuple(encoding_candidates)}"
        ) from last_error

    if df.empty:
        raise DataIngestionError(f"Loaded DataFrame has 0 rows: {path}")

    missing_cols = sorted(REQUIRED_RAW_COLUMNS - set(df.columns))
    if missing_cols:
        raise DataIngestionError(
            f"Missing required columns in raw dataset: {missing_cols}"
        )

    logger.info("Ingested %d rows and %d columns.", df.shape[0], df.shape[1])
    return df


def profile_dataset(df: pd.DataFrame) -> dict:
    """Compute a structural and statistical profile of a DataFrame.

    Args:
        df: Input DataFrame to profile.

    Returns:
        Dictionary containing shape, missing values, duplicates, dtypes, and
        numeric summary statistics.
    """
    missing_counts = df.isna().sum()
    missing_pct = (missing_counts / len(df) * 100).round(2)

    profile = {
        "row_count": int(df.shape[0]),
        "column_count": int(df.shape[1]),
        "duplicate_rows": int(df.duplicated().sum()),
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "missing_values": {
            col: {"count": int(missing_counts[col]), "pct": float(missing_pct[col])}
            for col in df.columns
            if missing_counts[col] > 0
        },
        "numeric_summary": df.select_dtypes(include="number").describe().round(4).to_dict(),
    }
    return profile
