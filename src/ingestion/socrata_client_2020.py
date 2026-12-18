
import random
import time
import requests

from config.settings import (
    NYC_APP_TOKEN,
    NYC_DATASETS,
)

DATASET_ID = "erm2-nwe9"
API_URL = NYC_DATASETS["service_requests_2020_present"]["url"]

METADATA_URL = (
    f"https://data.cityofnewyork.us/api/views/{DATASET_ID}.json"
)

BATCH_SIZE = 50_000
MAX_RETRIES = 8
REQUEST_TIMEOUT = 300


def create_session():
    session = requests.Session()
    session.headers.update({
        "X-App-Token": NYC_APP_TOKEN,
        "Accept": "application/json",
    })
    return session


def api_get_json(session, url, params=None):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = session.get(
                url,
                params=params,
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()

            data = response.json()

            if not isinstance(data, list):
                raise ValueError(
                    f"Unexpected API response: {type(data).__name__}"
                )

            return data

        except (requests.RequestException, ValueError):
            if attempt == MAX_RETRIES:
                raise

            wait_seconds = min(
                120,
                (2 ** (attempt - 1)) + random.uniform(1, 3),
            )

            print(
                f"API retry {attempt}/{MAX_RETRIES}. "
                f"Waiting {wait_seconds:.1f} seconds..."
            )
            time.sleep(wait_seconds)

    raise RuntimeError("NYC Open Data API request failed.")


def get_official_schema(session):
    response = session.get(
        METADATA_URL,
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()

    metadata = response.json()

    if metadata.get("id") != DATASET_ID:
        raise ValueError("Metadata dataset ID mismatch.")

    columns = [
        column["fieldName"]
        for column in metadata["columns"]
        if column.get("fieldName")
    ]

    if len(columns) != 48:
        raise ValueError(
            f"Expected 48 columns, received {len(columns)}."
        )

    if "unique_key" not in columns:
        raise ValueError("unique_key missing from official schema.")

    return columns


def get_dataset_snapshot(session):
    params = {
        "$select": "count(*) as total, max(unique_key) as max_key"
    }

    result = api_get_json(session, API_URL, params)

    if len(result) != 1:
        raise ValueError("Invalid dataset snapshot response.")

    return {
        "expected_total": int(result[0]["total"]),
        "max_unique_key": int(result[0]["max_key"]),
    }


def fetch_batch(session, last_unique_key, max_unique_key):
    if last_unique_key is None:
        where_clause = f"unique_key <= '{max_unique_key}'"
    else:
        where_clause = (
            f"unique_key > '{last_unique_key}' "
            f"AND unique_key <= '{max_unique_key}'"
        )

    params = {
        "$where": where_clause,
        "$order": "unique_key ASC",
        "$limit": BATCH_SIZE,
    }

    return api_get_json(session, API_URL, params)


def validate_batch(records, api_columns, last_unique_key, max_unique_key):
    if len(records) > BATCH_SIZE:
        raise ValueError("Batch exceeds configured size.")

    if not records:
        return {
            "rows": 0,
            "first_key": None,
            "last_key": None,
        }

    keys = []

    for record in records:
        if not isinstance(record, dict):
            raise ValueError("Invalid record structure.")

        if "unique_key" not in record:
            raise ValueError("Record without unique_key.")

        unknown_columns = set(record) - set(api_columns)
        if unknown_columns:
            raise ValueError(
                f"Unexpected columns: {unknown_columns}"
            )

        keys.append(int(record["unique_key"]))

    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate unique_key inside batch.")

    if not all(a < b for a, b in zip(keys, keys[1:])):
        raise ValueError("Keys are not strictly increasing.")

    if last_unique_key is not None and keys[0] <= last_unique_key:
        raise ValueError("Pagination overlap detected.")

    if keys[-1] > max_unique_key:
        raise ValueError("Snapshot boundary exceeded.")

    return {
        "rows": len(records),
        "first_key": keys[0],
        "last_key": keys[-1],
    }
