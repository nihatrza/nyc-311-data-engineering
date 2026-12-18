"""DuckDB connection utilities for the Gold layer."""
from pathlib import Path
import duckdb


def connect_gold_database(db_path, read_only=False):
    path = Path(db_path).expanduser().resolve()

    if not read_only:
        path.parent.mkdir(parents=True, exist_ok=True)

    if read_only and not path.exists():
        raise FileNotFoundError(f"Gold database not found: {path}")

    return duckdb.connect(str(path), read_only=read_only)


def silver_view_exists(connection):
    result = connection.execute("""
        SELECT COUNT(*)
        FROM information_schema.tables
        WHERE table_name = 'silver_service_requests'
    """).fetchone()[0]
    return result > 0
