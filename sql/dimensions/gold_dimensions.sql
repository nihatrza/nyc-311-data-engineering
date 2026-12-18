CREATE OR REPLACE TABLE dim_agency AS
SELECT
    ROW_NUMBER() OVER (
        ORDER BY agency, agency_name
    ) AS agency_key,

    agency,
    agency_name

FROM (
    SELECT DISTINCT
        COALESCE(NULLIF(TRIM(agency), ''), 'UNKNOWN') AS agency,
        COALESCE(NULLIF(TRIM(agency_name), ''), 'UNKNOWN') AS agency_name
    FROM silver_service_requests
);

SELECT *
    FROM dim_agency
    ORDER BY agency_key
    LIMIT 20;

SELECT
        COUNT(*) AS total_agencies,
        COUNT(DISTINCT agency_key) AS unique_keys
    FROM dim_agency;

CREATE OR REPLACE TABLE gold_complaint_type_quality AS
SELECT
    unique_key,
    complaint_type AS original_complaint_type,

    CASE
        WHEN complaint_type = 'Select Message Type...'
            THEN 'INVALID_PLACEHOLDER'
        ELSE 'SUSPICIOUS_PAYLOAD'
    END AS quality_status,

    CASE
        WHEN complaint_type = 'Select Message Type...'
            THEN 'UNKNOWN'
        ELSE 'UNKNOWN'
    END AS cleaned_complaint_type

FROM silver_service_requests
WHERE
    LOWER(complaint_type) LIKE '%sleep%'
    OR LOWER(complaint_type) LIKE '%passwd%'
    OR LOWER(complaint_type) LIKE '%web-inf%'
    OR LOWER(complaint_type) LIKE '%select %'
    OR LOWER(complaint_type) LIKE '%doctype%'
    OR LOWER(complaint_type) LIKE '%xml%'
    OR LOWER(complaint_type) LIKE '%ognl%'
    OR complaint_type LIKE '%../%'
    OR complaint_type LIKE '%${%'
    OR complaint_type LIKE '%$(%'
    OR complaint_type LIKE '%file://%';

SELECT
    quality_status,
    COUNT(*) AS records,
    COUNT(DISTINCT unique_key) AS unique_records
FROM gold_complaint_type_quality
GROUP BY quality_status
ORDER BY quality_status;

CREATE OR REPLACE TABLE dim_complaint_type AS
WITH cleaned AS (
    SELECT
        s.unique_key,

        CASE
            WHEN q.unique_key IS NOT NULL THEN 'UNKNOWN'
            ELSE COALESCE(
                NULLIF(TRIM(s.complaint_type), ''),
                'UNKNOWN'
            )
        END AS complaint_type,

        COALESCE(
            NULLIF(TRIM(s.descriptor), ''),
            'UNKNOWN'
        ) AS descriptor,

        COALESCE(
            NULLIF(TRIM(s.descriptor_2), ''),
            'UNKNOWN'
        ) AS descriptor_2

    FROM silver_service_requests s
    LEFT JOIN gold_complaint_type_quality q
        ON s.unique_key = q.unique_key
),
distinct_combinations AS (
    SELECT DISTINCT
        complaint_type,
        descriptor,
        descriptor_2
    FROM cleaned
)
SELECT
    ROW_NUMBER() OVER (
        ORDER BY complaint_type, descriptor, descriptor_2
    ) AS complaint_type_key,
    complaint_type,
    descriptor,
    descriptor_2
FROM distinct_combinations;

SELECT
    COUNT(*) AS total_combinations,
    COUNT(DISTINCT complaint_type_key) AS unique_keys,
    COUNT(DISTINCT complaint_type) AS complaint_types
FROM dim_complaint_type;

SELECT *
FROM dim_complaint_type
WHERE complaint_type = 'UNKNOWN'
ORDER BY descriptor, descriptor_2
LIMIT 20;

CREATE OR REPLACE TABLE dim_status AS
SELECT
    ROW_NUMBER() OVER (ORDER BY status) AS status_key,
    status
FROM (
    SELECT DISTINCT
        COALESCE(NULLIF(TRIM(status), ''), 'UNKNOWN') AS status
    FROM silver_service_requests
);

SELECT
    COUNT(*) AS total_statuses,
    COUNT(DISTINCT status_key) AS unique_keys
FROM dim_status;

SELECT *
        FROM dim_status
        ORDER BY status_key;

CREATE OR REPLACE TABLE dim_location AS
WITH normalized AS (
    SELECT DISTINCT
        CASE
            WHEN UPPER(TRIM(borough)) IN (
                'BROOKLYN',
                'QUEENS',
                'MANHATTAN',
                'BRONX',
                'STATEN ISLAND'
            )
            THEN UPPER(TRIM(borough))
            ELSE COALESCE(NULLIF(TRIM(borough), ''), 'UNKNOWN')
        END AS borough,

        COALESCE(
            NULLIF(TRIM(incident_zip), ''),
            'UNKNOWN'
        ) AS incident_zip_raw,

        CASE
            WHEN REGEXP_MATCHES(
                TRIM(incident_zip),
                '^[0-9]{5}$'
            )
            AND TRIM(incident_zip) <> '00000'
                THEN TRIM(incident_zip)

            WHEN REGEXP_MATCHES(
                TRIM(incident_zip),
                '^[0-9]{5}-[0-9]{4}$'
            )
                THEN LEFT(TRIM(incident_zip), 5)

            ELSE 'UNKNOWN'
        END AS incident_zip,

        COALESCE(
            NULLIF(TRIM(community_board), ''),
            'UNKNOWN'
        ) AS community_board,

        COALESCE(
            NULLIF(TRIM(council_district), ''),
            'UNKNOWN'
        ) AS council_district

    FROM silver_service_requests
)
SELECT
    ROW_NUMBER() OVER (
        ORDER BY
            borough,
            incident_zip,
            incident_zip_raw,
            community_board,
            council_district
    ) AS location_key,
    borough,
    incident_zip,
    incident_zip_raw,
    community_board,
    council_district
FROM normalized;

SELECT
    COUNT(*) AS total_locations,
    COUNT(DISTINCT location_key) AS unique_keys,
    COUNT(DISTINCT incident_zip) AS normalized_zip_count,
    COUNT(DISTINCT incident_zip_raw) AS original_zip_count
FROM dim_location;

SELECT DISTINCT
    incident_zip_raw,
    incident_zip
FROM dim_location
WHERE incident_zip_raw <> incident_zip
ORDER BY incident_zip_raw
LIMIT 25;

CREATE OR REPLACE TABLE dim_date AS
WITH calendar AS (
    SELECT CAST(date_value AS DATE) AS full_date
    FROM generate_series(
        DATE '2000-01-01',
        DATE '2026-12-25',
        INTERVAL 1 DAY
    ) AS dates(date_value)
)
SELECT
    CAST(strftime(full_date, '%Y%m%d') AS INTEGER) AS date_key,
    full_date,
    YEAR(full_date) AS year,
    QUARTER(full_date) AS quarter,
    MONTH(full_date) AS month,
    strftime(full_date, '%B') AS month_name,
    DAY(full_date) AS day,
    DAYOFWEEK(full_date) AS day_of_week,
    strftime(full_date, '%A') AS day_name,
    CASE
        WHEN DAYOFWEEK(full_date) IN (0, 6) THEN TRUE
        ELSE FALSE
    END AS is_weekend
FROM calendar;

SELECT
    COUNT(*) AS total_dates,
    MIN(full_date) AS first_date,
    MAX(full_date) AS last_date,
    COUNT(DISTINCT date_key) AS unique_date_keys
FROM dim_date;

SELECT *
FROM dim_date
WHERE full_date IN (
    DATE '2000-01-01',
    DATE '2010-01-01',
    DATE '2026-11-26',
    DATE '2026-12-25'
)
ORDER BY full_date;
