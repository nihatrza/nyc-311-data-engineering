"""Gold layer quality audit helpers."""


def get_final_audit(connection):
    return connection.execute("""
        SELECT *
        FROM gold_final_audit
        ORDER BY check_name
    """).df()


def get_gold_table_counts(connection):
    tables = [
        "dim_date",
        "dim_agency",
        "dim_complaint_type",
        "dim_location",
        "dim_status",
        "fact_service_requests",
        "gold_monthly_kpis",
        "gold_complaint_kpis",
        "gold_agency_kpis",
        "gold_resolution_distribution",
        "gold_geographic_kpis",
    ]

    results = []
    for table in tables:
        count = connection.execute(
            f'SELECT COUNT(*) FROM "{table}"'
        ).fetchone()[0]
        results.append({"table_name": table, "row_count": count})

    return results
