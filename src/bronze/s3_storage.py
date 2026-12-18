
import json
from datetime import datetime, timezone

from botocore.exceptions import ClientError

from config.settings import S3_BUCKET


DATASET_ID = "76ig-c548"

S3_PREFIX = (
    "bronze/service_requests_2010_2019/"
    "keyset_batches"
)

CHECKPOINT_KEY = (
    "checkpoints/"
    "service_requests_2010_2019_keyset.json"
)


def load_checkpoint(s3_client):
    """Load ingestion progress from S3."""

    try:
        response = s3_client.get_object(
            Bucket=S3_BUCKET,
            Key=CHECKPOINT_KEY
        )

        checkpoint = json.loads(
            response["Body"].read().decode("utf-8")
        )

        print("Existing checkpoint found.")
        return checkpoint

    except ClientError as error:
        error_code = error.response["Error"]["Code"]

        if error_code in {"404", "NoSuchKey", "NotFound"}:
            print("No checkpoint found. Starting fresh.")

            return {
                "last_key": None,
                "next_batch": 1,
                "total_records": 0
            }

        raise


def save_checkpoint(s3_client, checkpoint):
    """Save ingestion progress to S3."""

    checkpoint_data = checkpoint.copy()

    checkpoint_data["updated_at"] = (
        datetime.now(timezone.utc).isoformat()
    )

    s3_client.put_object(
        Bucket=S3_BUCKET,
        Key=CHECKPOINT_KEY,
        Body=json.dumps(
            checkpoint_data,
            indent=4
        ).encode("utf-8"),
        ContentType="application/json"
    )


def upload_batch(
    s3_client,
    csv_data,
    batch_number,
    row_count,
    first_key,
    last_key
):
    """Upload a new CSV batch without overwriting existing objects."""

    s3_key = (
        f"{S3_PREFIX}/"
        f"batch_{batch_number:06d}.csv"
    )

    try:
        s3_client.head_object(
            Bucket=S3_BUCKET,
            Key=s3_key
        )

    except ClientError as error:
        error_code = error.response["Error"]["Code"]

        if error_code not in {"404", "NoSuchKey", "NotFound"}:
            raise

    else:
        raise FileExistsError(
            f"Batch already exists in S3: {s3_key}"
        )

    s3_client.put_object(
        Bucket=S3_BUCKET,
        Key=s3_key,
        Body=csv_data,
        ContentType="text/csv",
        Metadata={
            "dataset_id": DATASET_ID,
            "batch_number": str(batch_number),
            "row_count": str(row_count),
            "first_key": str(first_key),
            "last_key": str(last_key)
        }
    )

    return s3_key
