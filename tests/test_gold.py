import pytest
import duckdb

from src.gold.database import connect_gold_database, silver_view_exists
from src.gold.pipeline import run_gold_pipeline


def test_gold_execution_disabled_by_default():
    con = duckdb.connect(":memory:")
    try:
        with pytest.raises(RuntimeError, match="execute=True"):
            run_gold_pipeline(con)
    finally:
        con.close()


def test_missing_silver_source_blocks_pipeline():
    con = duckdb.connect(":memory:")
    try:
        with pytest.raises(RuntimeError, match="silver_service_requests"):
            run_gold_pipeline(con, execute=True)
    finally:
        con.close()


def test_silver_view_detection():
    con = duckdb.connect(":memory:")
    try:
        assert silver_view_exists(con) is False
        con.execute("CREATE VIEW silver_service_requests AS SELECT 1 AS id")
        assert silver_view_exists(con) is True
    finally:
        con.close()


def test_read_only_database_requires_existing_file(tmp_path):
    missing_db = tmp_path / "missing.duckdb"
    with pytest.raises(FileNotFoundError):
        connect_gold_database(missing_db, read_only=True)
