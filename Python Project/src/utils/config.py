"""Configuration loader for pipeline paths, date filters, and database settings."""

from dataclasses import dataclass
import os
from pathlib import Path
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class PipelineConfig:
    """Immutable configuration container for the ETL and analytics pipeline."""

    raw_data_path: Path
    processed_data_dir: Path
    report_output_dir: Path
    log_file_path: Path
    log_level: str
    filter_start_date: str | None
    filter_end_date: str | None
    oracle_user: str
    oracle_password: str
    oracle_dsn: str
    oracle_client_lib_dir: str | None


def load_config(env_path: Path | None = None) -> PipelineConfig:
    """Load configuration from ``.env`` (if present) and environment variables.

    Args:
        env_path: Optional explicit path to a ``.env`` file.

    Returns:
        Populated ``PipelineConfig`` instance.
    """
    load_dotenv(dotenv_path=env_path or (PROJECT_ROOT / ".env"), override=False)

    def _resolve(rel_or_abs: str) -> Path:
        p = Path(rel_or_abs)
        return p if p.is_absolute() else (PROJECT_ROOT / p)

    start_date = os.getenv("FILTER_START_DATE", "").strip() or None
    end_date = os.getenv("FILTER_END_DATE", "").strip() or None

    return PipelineConfig(
        raw_data_path=_resolve(
            os.getenv("RAW_DATA_PATH", "data/raw/retail_sales_raw.csv")
        ),
        processed_data_dir=_resolve(
            os.getenv("PROCESSED_DATA_DIR", "data/processed")
        ),
        report_output_dir=_resolve(os.getenv("REPORT_OUTPUT_DIR", "reports")),
        log_file_path=PROJECT_ROOT / "logs" / "etl_pipeline.log",
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        filter_start_date=start_date,
        filter_end_date=end_date,
        oracle_user=os.getenv("ORACLE_USER", "sales_analytics"),
        oracle_password=os.getenv("ORACLE_PASSWORD", ""),
        oracle_dsn=os.getenv("ORACLE_DSN", "localhost:1521/XEPDB1"),
        oracle_client_lib_dir=os.getenv("ORACLE_CLIENT_LIB_DIR", "").strip() or None,
    )
