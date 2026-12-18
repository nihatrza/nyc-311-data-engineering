import polars as pl

from src.silver.schema import (
    SILVER_COLUMNS,
    RAW_COLUMNS,
    QUALITY_FLAGS,
)
from src.silver.transformations import transform_silver_batch


def create_test_csv(tmp_path, rows):
    """Create a test CSV using the complete Bronze schema."""

    row_count = len(next(iter(rows.values())))

    data = {
        column: [""] * row_count
        for column in RAW_COLUMNS
    }

    data.update(rows)

    csv_path = tmp_path / "sample.csv"
    pl.DataFrame(data).write_csv(csv_path)

    return csv_path


def test_schema_column_counts():
    assert len(RAW_COLUMNS) == 48
    assert len(SILVER_COLUMNS) == 61
    assert len(QUALITY_FLAGS) == 8


def test_transform_creates_canonical_columns(tmp_path):
    csv_path = create_test_csv(tmp_path, {
        "unique_key": ["1001", "1002"],
        "created_date": [
            "2024-01-10 10:00:00",
            "2024-01-10 12:00:00",
        ],
        "closed_date": [
            "2024-01-11 10:00:00",
            "2024-01-09 10:00:00",
        ],
        "resolution_action_updated_date": [
            "2024-01-11 09:00:00",
            "2024-01-09 09:00:00",
        ],
    })

    result = transform_silver_batch(csv_path)

    assert result.columns == SILVER_COLUMNS
    assert result.height == 2
    assert result["created_year"].to_list() == [2024, 2024]


def test_closed_before_created_flag(tmp_path):
    csv_path = create_test_csv(tmp_path, {
        "unique_key": ["2001"],
        "created_date": ["2024-01-10 12:00:00"],
        "closed_date": ["2024-01-09 10:00:00"],
    })

    result = transform_silver_batch(csv_path)

    assert result["closed_before_created"].to_list() == [True]
