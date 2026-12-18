
from src.ingestion.socrata_client import (
    create_session,
    fetch_batch,
    validate_batch,
)

from src.bronze.s3_storage import (
    load_checkpoint,
    save_checkpoint,
    upload_batch,
)

from config.settings import get_s3_client


def run_ingestion():
    """Run resumable NYC 311 2010–2019 Bronze ingestion."""

    s3_client = get_s3_client()
    session = create_session()

    try:
        checkpoint = load_checkpoint(s3_client)

        last_key = checkpoint["last_key"]
        batch_number = checkpoint["next_batch"]
        total_records = checkpoint["total_records"]

        print("\nNYC 311 Bronze Ingestion")
        print("-" * 40)
        print(f"Starting batch: {batch_number}")
        print(f"Previous records: {total_records:,}")
        print(f"Last unique_key: {last_key}")

        while True:
            print(f"\nFetching batch {batch_number}...")

            csv_data = fetch_batch(
                session,
                last_key=last_key
            )

            if not csv_data.strip():
                print("No more records available.")
                break

            validation = validate_batch(
                csv_data,
                previous_key=last_key
            )

            if validation["rows"] == 0:
                print("Empty batch received.")
                break

            s3_key = upload_batch(
                s3_client=s3_client,
                csv_data=csv_data,
                batch_number=batch_number,
                row_count=validation["rows"],
                first_key=validation["first_key"],
                last_key=validation["last_key"],
            )

            # Update progress only after successful S3 upload.
            total_records += validation["rows"]
            last_key = validation["last_key"]
            batch_number += 1

            checkpoint = {
                "dataset_id": "76ig-c548",
                "last_key": last_key,
                "next_batch": batch_number,
                "total_records": total_records,
                "batch_size": 50_000,
            }

            save_checkpoint(
                s3_client,
                checkpoint
            )

            print(f"Uploaded: {s3_key}")
            print(f"Rows in batch: {validation['rows']:,}")
            print(f"Total records: {total_records:,}")
            print(f"Last unique_key: {last_key}")

        print("\nIngestion process finished.")
        print(f"Total records: {total_records:,}")
        print(f"Next batch: {batch_number}")

    finally:
        session.close()


if __name__ == "__main__":
    run_ingestion()
