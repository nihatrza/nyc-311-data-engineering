
import os
from pathlib import Path

import boto3
from dotenv import load_dotenv


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(ENV_FILE)


# AWS configuration
AWS_REGION = os.getenv("AWS_DEFAULT_REGION", "eu-north-1")
S3_BUCKET = os.getenv("S3_BUCKET")

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")


# NYC Open Data configuration
NYC_APP_TOKEN = os.getenv("NYC_APP_TOKEN")

NYC_DATASETS = {
    "service_requests_2010_2019": {
        "id": "76ig-c548",
        "url": "https://data.cityofnewyork.us/resource/76ig-c548.csv",
    },
    "service_requests_2020_present": {
        "id": "erm2-nwe9",
        "url": "https://data.cityofnewyork.us/resource/erm2-nwe9.json",
    },
}


def validate_config():
    required = {
        "S3_BUCKET": S3_BUCKET,
        "NYC_APP_TOKEN": NYC_APP_TOKEN,
        "AWS_ACCESS_KEY_ID": AWS_ACCESS_KEY_ID,
        "AWS_SECRET_ACCESS_KEY": AWS_SECRET_ACCESS_KEY,
    }

    missing = [
        name for name, value in required.items()
        if not value
    ]

    if missing:
        raise EnvironmentError(
            f"Missing environment variables: {', '.join(missing)}"
        )


def get_s3_client():
    validate_config()

    session = boto3.Session(
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        region_name=AWS_REGION,
    )

    return session.client("s3")
