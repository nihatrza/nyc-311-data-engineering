import polars as pl
from src.silver.schema import SILVER_COLUMNS
from datetime import datetime


COMPUTED_REGION_COLUMNS = [
    ":@computed_region_92fq_4b7q",
    ":@computed_region_f5dn_yrer",
    ":@computed_region_sbqj_enih",
    ":@computed_region_yeji_bk3q",
]

DATE_COLUMNS = {
    "created_date": "created_date_ts",
    "closed_date": "closed_date_ts",
    "due_date": "due_date_ts",
    "resolution_action_updated_date": "resolution_action_updated_date_ts",
}

DATE_CUTOFF = datetime(2026, 12, 31, 23, 59, 59)


def transform_silver_batch(csv_path, canonical_columns=SILVER_COLUMNS):
    """
    Transform a Bronze CSV batch into the standardized Silver DataFrame.
    """

    df = pl.read_csv(
        str(csv_path),
        infer_schema=False,
        try_parse_dates=False,
    )

    missing_columns = [
        col for col in COMPUTED_REGION_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        df = df.with_columns([
            pl.lit(None, dtype=pl.String).alias(col)
            for col in missing_columns
        ])

    df = df.with_columns([
        pl.col(source)
        .str.strip_chars()
        .str.to_datetime(strict=False)
        .alias(target)
        for source, target in DATE_COLUMNS.items()
    ])

    closed = pl.col("closed_date_ts")
    created = pl.col("created_date_ts")
    updated = pl.col("resolution_action_updated_date_ts")

    df = df.with_columns([
        (closed < datetime(2000, 1, 1))
        .fill_null(False)
        .alias("closed_date_placeholder_1900"),

        (closed > DATE_CUTOFF)
        .fill_null(False)
        .alias("closed_date_future_anomaly"),

        (updated > DATE_CUTOFF)
        .fill_null(False)
        .alias("updated_date_future_anomaly"),

        *[
            (
                pl.col(source).is_not_null()
                & (pl.col(source).str.strip_chars() != "")
                & pl.col(target).is_null()
            ).alias(f"{source}_parse_invalid")
            for source, target in DATE_COLUMNS.items()
        ],

        (closed < created)
        .fill_null(False)
        .alias("closed_before_created"),
    ])

    df = df.with_columns([
        pl.when(
            pl.col("closed_date_placeholder_1900")
            | pl.col("closed_date_future_anomaly")
        )
        .then(None)
        .otherwise(pl.col("closed_date_ts"))
        .alias("closed_date_ts"),

        pl.when(pl.col("updated_date_future_anomaly"))
        .then(None)
        .otherwise(pl.col("resolution_action_updated_date_ts"))
        .alias("resolution_action_updated_date_ts"),
    ])

    df = df.with_columns(
        pl.col("created_date_ts")
        .dt.year()
        .cast(pl.Int32)
        .alias("created_year")
    )

    if canonical_columns is not None:
        df = df.select(canonical_columns)

    return df
