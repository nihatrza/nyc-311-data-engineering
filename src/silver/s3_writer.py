from pathlib import Path


def write_silver_parquet(
    df,
    local_path,
    compression="snappy",
):
    """
    Write a Silver DataFrame to local Parquet storage.
    """
    local_path = Path(local_path)
    local_path.parent.mkdir(parents=True, exist_ok=True)

    df.write_parquet(
        local_path,
        compression=compression,
    )

    if not local_path.exists() or local_path.stat().st_size == 0:
        raise RuntimeError("Silver Parquet file is empty or missing!")

    return local_path


def upload_silver_parquet(
    s3_client,
    bucket,
    local_path,
    silver_key,
    rows,
    columns,
    schema_version="silver_v1",
):
    """
    Upload a Silver Parquet file to S3 with metadata and verify its size.
    """
    local_path = Path(local_path)
    local_size = local_path.stat().st_size

    s3_client.upload_file(
        str(local_path),
        bucket,
        silver_key,
        ExtraArgs={
            "Metadata": {
                "rows": str(rows),
                "columns": str(columns),
                "schema_version": schema_version,
            }
        },
    )

    result = s3_client.head_object(
        Bucket=bucket,
        Key=silver_key,
    )

    if result["ContentLength"] != local_size:
        raise RuntimeError("S3 upload size verification failed!")

    return result
