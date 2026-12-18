from pathlib import Path


def list_s3_objects(s3_client, bucket, prefix):
    """
    List all S3 objects under a given prefix using pagination.
    """
    paginator = s3_client.get_paginator("list_objects_v2")

    objects = []

    for page in paginator.paginate(
        Bucket=bucket,
        Prefix=prefix,
    ):
        objects.extend(page.get("Contents", []))

    return objects


def list_bronze_csv_keys(s3_client, bucket, prefix):
    """
    Return sorted Bronze CSV object keys under a prefix.
    """
    objects = list_s3_objects(
        s3_client=s3_client,
        bucket=bucket,
        prefix=prefix,
    )

    return sorted(
        obj["Key"]
        for obj in objects
        if obj["Key"].lower().endswith(".csv")
    )


def list_silver_parquet_keys(s3_client, bucket, prefix):
    """
    Return sorted Silver Parquet object keys under a prefix.
    """
    objects = list_s3_objects(
        s3_client=s3_client,
        bucket=bucket,
        prefix=prefix,
    )

    return sorted(
        obj["Key"]
        for obj in objects
        if obj["Key"].lower().endswith(".parquet")
    )
