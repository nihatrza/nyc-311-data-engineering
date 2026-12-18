
import csv
import io
import time

import requests

from config.settings import NYC_DATASETS, NYC_APP_TOKEN


# API configuration
DATASET_ID = NYC_DATASETS["service_requests_2010_2019"]["id"]
API_URL = NYC_DATASETS["service_requests_2010_2019"]["url"]

BATCH_SIZE = 50_000
MAX_RETRIES = 8

CONNECT_TIMEOUT = 30
READ_TIMEOUT = 600

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

HEADERS = {
    "X-App-Token": NYC_APP_TOKEN
}


def create_session():
    """Create an HTTP session for NYC Open Data API."""
    return requests.Session()


def fetch_batch(session, last_key=None):
    """
    Fetch one CSV batch using unique_key keyset pagination.

    The next batch starts after the previous batch's last unique_key.
    """

    params = {
        "$limit": BATCH_SIZE,
        "$order": "unique_key ASC"
    }

    if last_key is not None:
        params["$where"] = f"unique_key > '{last_key}'"

    for attempt in range(1, MAX_RETRIES + 1):

        try:
            response = session.get(
                API_URL,
                params=params,
                headers=HEADERS,
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT)
            )

            if response.status_code in RETRYABLE_STATUS_CODES:
                response.raise_for_status()

            response.raise_for_status()

            return response.content

        except requests.exceptions.RequestException:

            if attempt == MAX_RETRIES:
                raise

            wait_time = min(
                30 * (2 ** (attempt - 1)),
                300
            )

            print(
                f"API retry {attempt}/{MAX_RETRIES}. "
                f"Waiting {wait_time} seconds..."
            )

            time.sleep(wait_time)

    raise RuntimeError("NYC Open Data API request failed.")


def validate_batch(csv_data, previous_key=None):
    """
    Validate CSV structure and unique_key ordering.

    Returns row count and first/last unique_key.
    """

    text = csv_data.decode("utf-8-sig")

    reader = csv.DictReader(io.StringIO(text))

    if not reader.fieldnames:
        raise ValueError("CSV header is missing.")

    if "unique_key" not in reader.fieldnames:
        raise ValueError(
            f"unique_key column is missing. "
            f"Available columns: {reader.fieldnames}"
        )

    row_count = 0
    first_key = None
    last_key = None

    previous_numeric_key = (
        int(previous_key) if previous_key is not None else None
    )

    for row in reader:

        key = row.get("unique_key")

        if not key:
            raise ValueError(
                "A record without unique_key was found."
            )

        numeric_key = int(key)

        if (
            previous_numeric_key is not None
            and numeric_key <= previous_numeric_key
        ):
            raise ValueError(
                f"Non-increasing unique_key detected: {key}"
            )

        if first_key is None:
            first_key = key

        last_key = key
        previous_numeric_key = numeric_key
        row_count += 1

    return {
        "rows": row_count,
        "first_key": first_key,
        "last_key": last_key
    }
