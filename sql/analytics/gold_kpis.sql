CREATE OR REPLACE TABLE gold_monthly_kpis AS
SELECT
    d.year,
    d.month,
    MIN(d.full_date) AS month_start,
    l.borough,

    COUNT(*) AS total_requests,

    COUNT(*) FILTER (
        WHERE f.closed_date_key IS NOT NULL
    ) AS closed_requests,

    COUNT(*) FILTER (
        WHERE f.closed_date_key IS NULL
    ) AS requests_without_valid_closed_date,

    ROUND(AVG(f.resolution_hours), 2) AS avg_resolution_hours,

    ROUND(MEDIAN(f.resolution_hours), 2) AS median_resolution_hours,

    COUNT(*) FILTER (
        WHERE f.is_long_resolution = TRUE
    ) AS long_resolution_requests

FROM fact_service_requests f
JOIN dim_date d
    ON f.created_date_key = d.date_key
JOIN dim_location l
    ON f.location_key = l.location_key

GROUP BY
    d.year,
    d.month,
    l.borough;

SELECT *
FROM gold_monthly_kpis
ORDER BY year DESC, month DESC, total_requests DESC
LIMIT 20;

CREATE OR REPLACE TABLE gold_complaint_kpis AS
SELECT
    d.complaint_type,

    COUNT(*) AS total_requests,

    COUNT(*) FILTER (
        WHERE f.closed_date_key IS NOT NULL
    ) AS valid_closed_requests,

    COUNT(*) FILTER (
        WHERE f.closed_date_key IS NULL
    ) AS requests_without_valid_closed_date,

    ROUND(AVG(f.resolution_hours), 2) AS avg_resolution_hours,

    ROUND(MEDIAN(f.resolution_hours), 2) AS median_resolution_hours,

    COUNT(*) FILTER (
        WHERE f.is_long_resolution = TRUE
    ) AS long_resolution_requests,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE f.is_long_resolution = TRUE
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS long_resolution_pct

FROM fact_service_requests f
JOIN dim_complaint_type d
    ON f.complaint_type_key = d.complaint_type_key

GROUP BY
    d.complaint_type;

SELECT *
FROM gold_complaint_kpis
ORDER BY total_requests DESC
LIMIT 20;

CREATE OR REPLACE TABLE gold_agency_kpis AS
SELECT
    a.agency,
    a.agency_name,

    COUNT(*) AS total_requests,

    COUNT(*) FILTER (
        WHERE f.closed_date_key IS NOT NULL
    ) AS valid_closed_requests,

    COUNT(*) FILTER (
        WHERE f.closed_date_key IS NULL
    ) AS requests_without_valid_closed_date,

    COUNT(DISTINCT f.complaint_type_key) AS complaint_types_count,

    ROUND(AVG(f.resolution_hours), 2) AS avg_resolution_hours,

    ROUND(MEDIAN(f.resolution_hours), 2) AS median_resolution_hours,

    COUNT(*) FILTER (
        WHERE f.is_long_resolution = TRUE
    ) AS long_resolution_requests,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE f.is_long_resolution = TRUE
        ) / COUNT(*),
        2
    ) AS long_resolution_pct

FROM fact_service_requests f
JOIN dim_agency a
    ON f.agency_key = a.agency_key

GROUP BY
    a.agency,
    a.agency_name;

SELECT *
FROM gold_agency_kpis
ORDER BY total_requests DESC
LIMIT 20;

CREATE OR REPLACE TABLE gold_resolution_distribution AS

WITH resolution_counts AS (
    SELECT
        l.borough,
        f.resolution_bucket,
        COUNT(*) AS request_count,
        ROUND(AVG(f.resolution_hours), 2) AS avg_resolution_hours,
        ROUND(MEDIAN(f.resolution_hours), 2) AS median_resolution_hours

    FROM fact_service_requests f
    JOIN dim_location l
        ON f.location_key = l.location_key

    GROUP BY
        l.borough,
        f.resolution_bucket
)

SELECT
    borough,
    resolution_bucket,
    request_count,

    ROUND(
        100.0 * request_count /
        SUM(request_count) OVER (PARTITION BY borough),
        2
    ) AS borough_request_pct,

    avg_resolution_hours,
    median_resolution_hours

FROM resolution_counts;

SELECT *
FROM gold_resolution_distribution
ORDER BY borough, request_count DESC;

CREATE OR REPLACE TABLE gold_geographic_kpis AS
SELECT
    l.borough,
    l.incident_zip,
    l.community_board,
    l.council_district,

    COUNT(*) AS total_requests,

    COUNT(*) FILTER (
        WHERE f.closed_date_key IS NOT NULL
    ) AS valid_closed_requests,

    COUNT(*) FILTER (
        WHERE f.is_long_resolution = TRUE
    ) AS long_resolution_requests,

    ROUND(AVG(f.resolution_hours), 2) AS avg_resolution_hours,
    ROUND(MEDIAN(f.resolution_hours), 2) AS median_resolution_hours,

    ROUND(AVG(TRY_CAST(f.latitude AS DOUBLE)), 6) AS avg_latitude,
    ROUND(AVG(TRY_CAST(f.longitude AS DOUBLE)), 6) AS avg_longitude

FROM fact_service_requests f
JOIN dim_location l
    ON f.location_key = l.location_key

GROUP BY
    l.borough,
    l.incident_zip,
    l.community_board,
    l.council_district;

SELECT *
FROM gold_geographic_kpis
ORDER BY total_requests DESC
LIMIT 20;
