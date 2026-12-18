CREATE OR REPLACE TABLE fact_service_requests AS

WITH source_cleaned AS (
    SELECT
        s.*,

        COALESCE(NULLIF(TRIM(s.agency), ''), 'UNKNOWN') AS agency_clean,
        COALESCE(NULLIF(TRIM(s.agency_name), ''), 'UNKNOWN') AS agency_name_clean,

        CASE
            WHEN q.unique_key IS NOT NULL THEN 'UNKNOWN'
            ELSE COALESCE(NULLIF(TRIM(s.complaint_type), ''), 'UNKNOWN')
        END AS complaint_type_clean,

        COALESCE(NULLIF(TRIM(s.descriptor), ''), 'UNKNOWN') AS descriptor_clean,
        COALESCE(NULLIF(TRIM(s.descriptor_2), ''), 'UNKNOWN') AS descriptor_2_clean,

        CASE
            WHEN UPPER(TRIM(s.borough)) IN
                ('BROOKLYN', 'QUEENS', 'MANHATTAN', 'BRONX', 'STATEN ISLAND')
            THEN UPPER(TRIM(s.borough))
            ELSE COALESCE(NULLIF(TRIM(s.borough), ''), 'UNKNOWN')
        END AS borough_clean,

        COALESCE(NULLIF(TRIM(s.incident_zip), ''), 'UNKNOWN') AS incident_zip_raw_clean,

        CASE
            WHEN REGEXP_MATCHES(TRIM(s.incident_zip), '^[0-9]{5}$')
             AND TRIM(s.incident_zip) <> '00000'
                THEN TRIM(s.incident_zip)
            WHEN REGEXP_MATCHES(TRIM(s.incident_zip), '^[0-9]{5}-[0-9]{4}$')
                THEN LEFT(TRIM(s.incident_zip), 5)
            ELSE 'UNKNOWN'
        END AS incident_zip_clean,

        COALESCE(NULLIF(TRIM(s.community_board), ''), 'UNKNOWN') AS community_board_clean,
        COALESCE(NULLIF(TRIM(s.council_district), ''), 'UNKNOWN') AS council_district_clean,
        COALESCE(NULLIF(TRIM(s.status), ''), 'UNKNOWN') AS status_clean

    FROM silver_service_requests s
    LEFT JOIN gold_complaint_type_quality q
        ON s.unique_key = q.unique_key
),

joined AS (
    SELECT
        s.*,

        dd_created.date_key AS created_date_key,

        CASE
            WHEN s.closed_date_placeholder_1900
              OR s.closed_date_future_anomaly
              OR s.closed_date_parse_invalid
                THEN NULL
            ELSE dd_closed.date_key
        END AS closed_date_key,

        CASE
            WHEN s.due_date_parse_invalid
              OR CAST(s.due_date_ts AS DATE) = DATE '1900-01-02'
                THEN NULL
            ELSE dd_due.date_key
        END AS due_date_key,

        da.agency_key,
        dc.complaint_type_key,
        dl.location_key,
        ds.status_key

    FROM source_cleaned s

    LEFT JOIN dim_date dd_created
        ON CAST(s.created_date_ts AS DATE) = dd_created.full_date

    LEFT JOIN dim_date dd_closed
        ON CAST(s.closed_date_ts AS DATE) = dd_closed.full_date

    LEFT JOIN dim_date dd_due
        ON CAST(s.due_date_ts AS DATE) = dd_due.full_date

    LEFT JOIN dim_agency da
        ON s.agency_clean = da.agency
       AND s.agency_name_clean = da.agency_name

    LEFT JOIN dim_complaint_type dc
        ON s.complaint_type_clean = dc.complaint_type
       AND s.descriptor_clean = dc.descriptor
       AND s.descriptor_2_clean = dc.descriptor_2

    LEFT JOIN dim_location dl
        ON s.borough_clean = dl.borough
       AND s.incident_zip_clean = dl.incident_zip
       AND s.incident_zip_raw_clean = dl.incident_zip_raw
       AND s.community_board_clean = dl.community_board
       AND s.council_district_clean = dl.council_district

    LEFT JOIN dim_status ds
        ON s.status_clean = ds.status
)

SELECT
    unique_key,

    created_date_key,
    closed_date_key,
    due_date_key,

    agency_key,
    complaint_type_key,
    location_key,
    status_key,

    1 AS request_count,

    CASE
        WHEN created_date_ts IS NOT NULL
         AND closed_date_ts IS NOT NULL
         AND closed_date_ts >= created_date_ts
         AND NOT closed_date_future_anomaly
         AND NOT closed_date_placeholder_1900
         AND NOT closed_before_created
        THEN DATE_DIFF('second', created_date_ts, closed_date_ts) / 3600.0
        ELSE NULL
    END AS resolution_hours,

    created_date_ts,
    closed_date_ts,
    due_date_ts,
    resolution_action_updated_date_ts,

    incident_address,
    street_name,
    cross_street_1,
    cross_street_2,
    intersection_street_1,
    intersection_street_2,
    landmark,
    latitude,
    longitude,
    location,
    open_data_channel_type,
    resolution_description,
    facility_type,
    location_type,

    closed_date_placeholder_1900,
    closed_date_future_anomaly,
    updated_date_future_anomaly,
    created_date_parse_invalid,
    closed_date_parse_invalid,
    due_date_parse_invalid,
    resolution_action_updated_date_parse_invalid,
    closed_before_created,

    created_year,
    _dataset

FROM joined;

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT unique_key) AS unique_requests,
    SUM(request_count) AS total_request_count,
    COUNT(*) FILTER (WHERE agency_key IS NULL) AS missing_agency_key,
    COUNT(*) FILTER (WHERE complaint_type_key IS NULL) AS missing_complaint_key,
    COUNT(*) FILTER (WHERE location_key IS NULL) AS missing_location_key,
    COUNT(*) FILTER (WHERE status_key IS NULL) AS missing_status_key
FROM fact_service_requests;

ALTER TABLE fact_service_requests
ADD COLUMN resolution_bucket VARCHAR;

ALTER TABLE fact_service_requests
ADD COLUMN is_long_resolution BOOLEAN;

UPDATE fact_service_requests
SET
    resolution_bucket = CASE
        WHEN resolution_hours IS NULL THEN 'Unknown'
        WHEN resolution_hours < 24 THEN 'Under 1 day'
        WHEN resolution_hours < 168 THEN '1-7 days'
        WHEN resolution_hours < 720 THEN '7-30 days'
        WHEN resolution_hours < 2160 THEN '30-90 days'
        WHEN resolution_hours < 8760 THEN '90 days-1 year'
        WHEN resolution_hours < 17520 THEN '1-2 years'
        ELSE 'Over 2 years'
    END,

    is_long_resolution = CASE
        WHEN resolution_hours IS NULL THEN NULL
        WHEN resolution_hours > 8760 THEN TRUE
        ELSE FALSE
    END;

SELECT
    resolution_bucket,
    COUNT(*) AS request_count,
    ROUND(AVG(resolution_hours), 2) AS avg_hours,
    COUNT(*) FILTER (WHERE is_long_resolution) AS long_resolution_count
FROM fact_service_requests
GROUP BY resolution_bucket
ORDER BY
    CASE resolution_bucket
        WHEN 'Under 1 day' THEN 1
        WHEN '1-7 days' THEN 2
        WHEN '7-30 days' THEN 3
        WHEN '30-90 days' THEN 4
        WHEN '90 days-1 year' THEN 5
        WHEN '1-2 years' THEN 6
        WHEN 'Over 2 years' THEN 7
        ELSE 8
    END;
