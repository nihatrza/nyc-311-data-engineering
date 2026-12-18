
import csv
import io
import time

from config.settings import get_s3_client
from src.ingestion.socrata_client_2020 import (
    BATCH_SIZE,
    create_session,
    fetch_batch,
    get_dataset_snapshot,
    get_official_schema,
    validate_batch,
)
from src.bronze.s3_storage_2020 import (
    load_checkpoint,
    save_checkpoint,
    upload_batch,
)


DATASET_ID = "erm2-nwe9"
SLEEP_BETWEEN_BATCHES = 0.3


def records_to_csv(records, api_columns):
    buffer = io.StringIO(newline="")

    writer = csv.DictWriter(
        buffer,
        fieldnames=api_columns,
        extrasaction="raise",
        restval="",
        quoting=csv.QUOTE_MINIMAL,
    )

    writer.writeheader()

    for record in records:
        normalized_record = {
            column: (
                "" if record.get(column) is None
                else record.get(column)
            )
            for column in api_columns
        }
        writer.writerow(normalized_record)

    return buffer.getvalue().encode("utf-8")


def run_ingestion(allow_ingestion=False):
    """
    Resume 2020-present ingestion only when explicitly allowed.

    A completed checkpoint is never overwritten or re-ingested.
    """

    s3_client = get_s3_client()
    checkpoint = load_checkpoint(s3_client)

    if checkpoint.get("completed") is True:
        print("Ingestion already completed.")
        print(f"Total records in checkpoint: {checkpoint.get('total_records')}")
        print(f"Last unique_key: {checkpoint.get('last_unique_key')}")
        print("No API batch requests or S3 writes performed.")
        return checkpoint

    if not allow_ingestion:
        raise RuntimeError(
            "Ingestion is not started. "
            "The checkpoint is incomplete. "
            "Explicit permission is required to continue ingestion."
        )

    session = create_session()

    try:
        api_columns = get_official_schema(session)
        snapshot = get_dataset_snapshot(session)

        if checkpoint.get("next_batch", 1) == 1:
            checkpoint.update({
                "dataset_id": DATASET_ID,
                "batch_size": BATCH_SIZE,
                "next_batch": 1,
                "last_unique_key": None,
                "total_records": 0,
                "expected_total": snapshot["expected_total"],
                "max_unique_key": snapshot["max_unique_key"],
                "completed": False,
            })
        else:
            if checkpoint.get("dataset_id") != DATASET_ID:
                raise ValueError("Checkpoint dataset ID mismatch.")

            if checkpoint.get("batch_size") != BATCH_SIZE:
                raise ValueError("Checkpoint batch size mismatch.")

            if not checkpoint.get("max_unique_key"):
                raise ValueError("Checkpoint snapshot boundary is missing.")

        while checkpoint["total_records"] < checkpoint["expected_total"]:
            batch_number = checkpoint["next_batch"]
            last_key = checkpoint["last_unique_key"]

            records = fetch_batch(
                session,
                last_unique_key=last_key,
                max_unique_key=checkpoint["max_unique_key"],
            )

            validation = validate_batch(
                records,
                api_columns,
                last_unique_key=(
                    int(last_key) if last_key is not None else None
                ),
                max_unique_key=int(checkpoint["max_unique_key"]),
            )

            if validation["rows"] == 0:
                raise RuntimeError(
                    "API returned an empty batch before reaching "
                    "the expected record count."
                )

            csv_data = records_to_csv(records, api_columns)

            s3_key = upload_batch(
                s3_client=s3_client,
                csv_data=csv_data,
                batch_number=batch_number,
                row_count=validation["rows"],
                first_key=validation["first_key"],
                last_key=validation["last_key"],
            )

            checkpoint["total_records"] += validation["rows"]
            checkpoint["last_unique_key"] = str(validation["last_key"])
            checkpoint["next_batch"] += 1

            save_checkpoint(s3_client, checkpoint)

            print(
                f"Batch {batch_number} uploaded | "
                f"Rows: {validation['rows']} | "
                f"Total: {checkpoint['total_records']} | "
                f"S3: {s3_key}"
            )

            time.sleep(SLEEP_BETWEEN_BATCHES)

        if checkpoint["total_records"] != checkpoint["expected_total"]:
            raise RuntimeError(
                "Final record count does not match the dataset snapshot."
            )

        checkpoint["completed"] = True
        save_checkpoint(s3_client, checkpoint)

        print("Ingestion completed successfully.")
        print(f"Total records: {checkpoint['total_records']}")

        return checkpoint

    finally:
        session.close()


if __name__ == "__main__":
    run_ingestion(allow_ingestion=False)
