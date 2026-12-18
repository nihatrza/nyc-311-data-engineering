SELECT
    COUNT(*) AS total_rows,

    COUNT(DISTINCT unique_key) AS unique_requests,

    COUNT(*) FILTER (
        WHERE created_date_key IS NULL
    ) AS missing_created_date_key,

    COUNT(*) FILTER (
        WHERE closed_date_key IS NULL
    ) AS missing_closed_date_key,

    COUNT(*) FILTER (
        WHERE due_date_key IS NULL
    ) AS missing_due_date_key,

    COUNT(*) FILTER (
        WHERE resolution_hours IS NOT NULL
    ) AS valid_resolution_records,

    ROUND(AVG(resolution_hours), 2) AS avg_resolution_hours,

    ROUND(MEDIAN(resolution_hours), 2) AS median_resolution_hours,

    COUNT(*) FILTER (
        WHERE resolution_hours < 0
    ) AS negative_resolution_records,

    COUNT(*) FILTER (
        WHERE closed_date_future_anomaly
    ) AS future_closed_anomalies,

    COUNT(*) FILTER (
        WHERE closed_date_placeholder_1900
    ) AS closed_date_placeholders,

    COUNT(*) FILTER (
        WHERE closed_before_created
    ) AS closed_before_created_records

FROM fact_service_requests;

SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT unique_key) AS unique_keys,
    COUNT(*) - COUNT(DISTINCT unique_key) AS duplicate_rows
FROM fact_service_requests;

SELECT
    'created_date_key' AS foreign_key,
    COUNT(*) FILTER (
        WHERE f.created_date_key IS NOT NULL
          AND d.date_key IS NULL
    ) AS orphan_records
FROM fact_service_requests f
LEFT JOIN dim_date d ON f.created_date_key = d.date_key

UNION ALL

SELECT
    'closed_date_key',
    COUNT(*) FILTER (
        WHERE f.closed_date_key IS NOT NULL
          AND d.date_key IS NULL
    )
FROM fact_service_requests f
LEFT JOIN dim_date d ON f.closed_date_key = d.date_key

UNION ALL

SELECT
    'due_date_key',
    COUNT(*) FILTER (
        WHERE f.due_date_key IS NOT NULL
          AND d.date_key IS NULL
    )
FROM fact_service_requests f
LEFT JOIN dim_date d ON f.due_date_key = d.date_key

UNION ALL

SELECT
    'agency_key',
    COUNT(*) FILTER (
        WHERE f.agency_key IS NOT NULL
          AND d.agency_key IS NULL
    )
FROM fact_service_requests f
LEFT JOIN dim_agency d ON f.agency_key = d.agency_key

UNION ALL

SELECT
    'complaint_type_key',
    COUNT(*) FILTER (
        WHERE f.complaint_type_key IS NOT NULL
          AND d.complaint_type_key IS NULL
    )
FROM fact_service_requests f
LEFT JOIN dim_complaint_type d
    ON f.complaint_type_key = d.complaint_type_key

UNION ALL

SELECT
    'location_key',
    COUNT(*) FILTER (
        WHERE f.location_key IS NOT NULL
          AND d.location_key IS NULL
    )
FROM fact_service_requests f
LEFT JOIN dim_location d ON f.location_key = d.location_key

UNION ALL

SELECT
    'status_key',
    COUNT(*) FILTER (
        WHERE f.status_key IS NOT NULL
          AND d.status_key IS NULL
    )
FROM fact_service_requests f
LEFT JOIN dim_status d ON f.status_key = d.status_key;

SELECT
    COUNT(*) AS total_fact_rows,
    COUNT(resolution_bucket) AS classified_rows,
    COUNT(*) FILTER (
        WHERE resolution_bucket = 'Unknown'
    ) AS unknown_rows,
    COUNT(*) FILTER (
        WHERE resolution_bucket IS NULL
    ) AS null_bucket_rows,
    COUNT(*) FILTER (
        WHERE is_long_resolution IS NULL
    ) AS null_long_resolution_flags,
    SUM(request_count) AS total_requests
FROM fact_service_requests;

WITH audit AS (

    SELECT
        'gold_monthly_kpis' AS table_name,
        COUNT(*) AS aggregate_rows,
        SUM(total_requests) AS total_requests
    FROM gold_monthly_kpis

    UNION ALL

    SELECT
        'gold_complaint_kpis',
        COUNT(*),
        SUM(total_requests)
    FROM gold_complaint_kpis

    UNION ALL

    SELECT
        'gold_agency_kpis',
        COUNT(*),
        SUM(total_requests)
    FROM gold_agency_kpis

    UNION ALL

    SELECT
        'gold_resolution_distribution',
        COUNT(*),
        SUM(request_count)
    FROM gold_resolution_distribution

    UNION ALL

    SELECT
        'gold_geographic_kpis',
        COUNT(*),
        SUM(total_requests)
    FROM gold_geographic_kpis
)

SELECT
    table_name,
    aggregate_rows,
    total_requests,
    45904641 AS expected_requests,
    total_requests - 45904641 AS difference,
    CASE
        WHEN total_requests = 45904641 THEN 'PASS'
        ELSE 'FAIL'
    END AS audit_status
FROM audit

UNION ALL

SELECT
    'fact_service_requests',
    COUNT(*),
    COUNT(*),
    45904641,
    COUNT(*) - 45904641,
    CASE
        WHEN COUNT(*) = 45904641 THEN 'PASS'
        ELSE 'FAIL'
    END
FROM fact_service_requests;

CREATE OR REPLACE TEMP TABLE gold_final_audit AS

WITH checks AS (

    SELECT
        'Monthly duplicate groups' AS check_name,
        COUNT(*) AS issue_count
    FROM (
        SELECT year, month, borough
        FROM gold_monthly_kpis
        GROUP BY year, month, borough
        HAVING COUNT(*) > 1
    )

    UNION ALL

    SELECT
        'Complaint duplicate groups',
        COUNT(*)
    FROM (
        SELECT complaint_type
        FROM gold_complaint_kpis
        GROUP BY complaint_type
        HAVING COUNT(*) > 1
    )

    UNION ALL

    SELECT
        'Agency duplicate groups',
        COUNT(*)
    FROM (
        SELECT agency, agency_name
        FROM gold_agency_kpis
        GROUP BY agency, agency_name
        HAVING COUNT(*) > 1
    )

    UNION ALL

    SELECT
        'Resolution duplicate groups',
        COUNT(*)
    FROM (
        SELECT borough, resolution_bucket
        FROM gold_resolution_distribution
        GROUP BY borough, resolution_bucket
        HAVING COUNT(*) > 1
    )

    UNION ALL

    SELECT
        'Geographic duplicate groups',
        COUNT(*)
    FROM (
        SELECT borough, incident_zip, community_board, council_district
        FROM gold_geographic_kpis
        GROUP BY borough, incident_zip, community_board, council_district
        HAVING COUNT(*) > 1
    )

    UNION ALL

    SELECT
        'Borough resolution percentage deviations',
        COUNT(*)
    FROM (
        SELECT
            borough,
            SUM(borough_request_pct) AS percentage_total
        FROM gold_resolution_distribution
        GROUP BY borough
        HAVING ABS(SUM(borough_request_pct) - 100) > 0.1
    )

    UNION ALL

    SELECT
        'Invalid geographic coordinates',
        COUNT(*)
    FROM gold_geographic_kpis
    WHERE
        (avg_latitude IS NOT NULL AND
            (avg_latitude < -90 OR avg_latitude > 90))
        OR
        (avg_longitude IS NOT NULL AND
            (avg_longitude < -180 OR avg_longitude > 180))
)

SELECT
    check_name,
    issue_count,
    CASE
        WHEN issue_count = 0 THEN 'PASS'
        ELSE 'REVIEW'
    END AS audit_status
FROM checks;

SELECT *
FROM gold_final_audit;
