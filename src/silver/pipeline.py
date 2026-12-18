import time
from pathlib import Path

from botocore.exceptions import ClientError

from src.silver.schema import SILVER_COLUMNS
from src.silver.transformations import transform_silver_batch
from src.silver.s3_inventory import list_bronze_csv_keys
from src.silver.s3_reader import download_bronze_batch
from src.silver.s3_writer import (
    write_silver_parquet,
    upload_silver_parquet,
)
from src.silver.progress_tracker import ProgressTracker


def silver_exists(s3_client, bucket, key):
    try:
        s3_client.head_object(
            Bucket=bucket,
            Key=key,
        )
        return True

    except ClientError as error:
        status = error.response["ResponseMetadata"]["HTTPStatusCode"]

        if status == 404:
            return False

        raise


def run_silver_pipeline(
    s3_client,
    bucket,
    dataset_prefixes,
    processing_dir,
    progress_file,
    expected_counts=None,
    execute=False,
):
    """
    Process Bronze CSV batches into Silver Parquet files.

    Execution is disabled by default to prevent accidental S3 uploads.
    """

    if not execute:
        raise RuntimeError(
            "Pipeline execution is disabled. "
            "Explicitly set execute=True to start processing."
        )

    processing_dir = Path(processing_dir)
    processing_dir.mkdir(parents=True, exist_ok=True)

    tracker = ProgressTracker(progress_file)

    stats = {
        "uploaded": 0,
        "skipped": 0,
        "rows": 0,
        "errors": 0,
    }

    start_all = time.perf_counter()

    for dataset, prefixes in dataset_prefixes.items():
        bronze_keys = list_bronze_csv_keys(
            s3_client,
            bucket,
            prefixes["bronze"],
        )

        if expected_counts and dataset in expected_counts:
            expected = expected_counts[dataset]

            if len(bronze_keys) != expected:
                raise RuntimeError(
                    f"{dataset}: Expected {expected} Bronze batches, "
                    f"found {len(bronze_keys)}"
                )

        print(f"\nProcessing dataset: {dataset}")
        print(f"Bronze batches: {len(bronze_keys)}")

        for index, bronze_key in enumerate(bronze_keys, start=1):
            batch_name = Path(bronze_key).stem
            silver_key = (
                prefixes["silver"] + batch_name + ".parquet"
            )

            print(
                f"\n[{index}/{len(bronze_keys)}] "
                f"{dataset} | {batch_name}"
            )

            if silver_exists(s3_client, bucket, silver_key):
                stats["skipped"] += 1
                print("Already exists in Silver. Skipped.")
                continue

            local_csv = None
            local_parquet = (
                processing_dir /
                f"{dataset}_{batch_name}.parquet"
            )

            batch_start = time.perf_counter()

            try:
                local_csv = download_bronze_batch(
                    s3_client=s3_client,
                    bucket=bucket,
                    bronze_key=bronze_key,
                    local_dir=processing_dir,
                    dataset_name=dataset,
                )

                df = transform_silver_batch(local_csv)

                if df.height == 0:
                    raise RuntimeError("Empty DataFrame!")

                if df.columns != SILVER_COLUMNS:
                    raise RuntimeError("Silver column order mismatch!")

                write_silver_parquet(
                    df=df,
                    local_path=local_parquet,
                    compression="snappy",
                )

                local_size = local_parquet.stat().st_size

                upload_silver_parquet(
                    s3_client=s3_client,
                    bucket=bucket,
                    local_path=local_parquet,
                    silver_key=silver_key,
                    rows=df.height,
                    columns=df.width,
                )

                elapsed = time.perf_counter() - batch_start

                tracker.record_success(
                    dataset=dataset,
                    batch=batch_name,
                    rows=df.height,
                    parquet_size_bytes=local_size,
                    elapsed_seconds=elapsed,
                )

                stats["uploaded"] += 1
                stats["rows"] += df.height

                print(f"Rows: {df.height:,}")
                print(f"Columns: {df.width}")
                print(f"Parquet size: {local_size / (1024 ** 2):.2f} MB")
                print(f"Elapsed: {elapsed:.2f} seconds")
                print("Upload verification: SUCCESS")

                local_csv.unlink(missing_ok=True)
                local_parquet.unlink(missing_ok=True)

            except Exception:
                stats["errors"] += 1
                print(f"ERROR processing batch: {batch_name}")
                print("Local files are preserved for inspection.")
                raise

    total_time = time.perf_counter() - start_all

    print("\n" + "=" * 50)
    print("SILVER PIPELINE SUMMARY")
    print("=" * 50)
    print("Uploaded:", stats["uploaded"])
    print("Skipped:", stats["skipped"])
    print("Rows processed:", f"{stats['rows']:,}")
    print("Errors:", stats["errors"])
    print(f"Total time: {total_time / 60:.2f} minutes")

    return stats
