from pathlib import Path


def download_bronze_batch(
    s3_client,
    bucket,
    bronze_key,
    local_dir,
    dataset_name,
):
    """
    Download one Bronze CSV batch from S3 to local processing storage.
    """
    local_dir = Path(local_dir)
    local_dir.mkdir(parents=True, exist_ok=True)

    batch_name = Path(bronze_key).stem
    local_csv = local_dir / f"{dataset_name}_{batch_name}.csv"

    s3_client.download_file(
        bucket,
        bronze_key,
        str(local_csv),
    )

    return local_csv
