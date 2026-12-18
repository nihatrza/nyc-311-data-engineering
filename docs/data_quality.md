# Data Quality and Validation

## 1. Overview

Data quality is a core component of the NYC 311 Data
Engineering pipeline.

The project implements validation across the Silver and
Gold layers to identify source inconsistencies, preserve
data integrity, and improve analytical reliability.

The processed dataset contains 45,904,641 service requests.

## 2. Data Quality Framework

```mermaid
flowchart TD
    A["Raw Bronze Data"]
    B["Schema Validation"]
    C["Timestamp Parsing"]
    D["Anomaly Detection"]
    E["Quality Flags"]
    F["Silver Parquet"]
    G["Gold Data Modeling"]
    H["Referential Integrity"]
    I["KPI Validation"]
    J["Analytics-Ready Data"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

## 3. Silver Layer Validation

The Silver layer uses Polars to identify and handle
source-level data inconsistencies.

### Schema Standardization

The historical and recent NYC 311 datasets contain
different source schemas.

| Dataset | Source Columns |
|---|---:|
| 2010-2019 | 44 |
| 2020-Present | 48 |
| Standardized Silver schema | 61 |

Missing computed-region columns are introduced where
required to maintain a consistent canonical schema.

### Timestamp Validation

Timestamp validation includes:

- Parsing source date strings.
- Detecting invalid date formats.
- Identifying placeholder dates.
- Detecting future-date anomalies.
- Identifying closed dates earlier than created dates.
- Preserving quality indicators for downstream analysis.

### Quality Flags

| Quality Flag | Description |
|---|---|
| created_date_parse_invalid | Invalid creation timestamp |
| closed_date_parse_invalid | Invalid closure timestamp |
| due_date_parse_invalid | Invalid due timestamp |
| resolution_action_updated_date_parse_invalid | Invalid update timestamp |
| closed_date_placeholder_1900 | Historical placeholder closure date |
| closed_date_future_anomaly | Closure date beyond the configured cutoff |
| updated_date_future_anomaly | Update date beyond the configured cutoff |
| closed_before_created | Closure timestamp earlier than creation |

## 4. Detected Data Anomalies

| Anomaly | Affected Records |
|---|---:|
| Closed before created | 284,467 |
| Placeholder closed dates | 5,917 |
| Future closed-date anomalies | 10 |
| Missing unique keys | 0 |

Anomaly counts are not necessarily mutually exclusive.
A single record may contain multiple quality issues.

## 5. Data Quality Handling Strategy

The pipeline distinguishes between identifying invalid
values and removing complete service request records.

| Issue | Handling Strategy |
|---|---|
| Missing source columns | Add nullable columns |
| Invalid timestamp strings | Parse as null and flag |
| Placeholder closed dates | Flag and nullify analytical timestamp |
| Future closed dates | Flag and nullify analytical timestamp |
| Future update dates | Flag and nullify analytical timestamp |
| Closed before created | Preserve record and flag anomaly |
| Invalid resolution duration | Exclude from valid duration calculations |

This approach preserves source records while preventing
invalid timestamps from distorting analytical metrics.

## 6. Gold Layer Validation

The Gold layer performs SQL-based validation using DuckDB.

### Referential Integrity

Fact-to-dimension relationships are checked to identify
unmatched dimension references.

| Validation | Result |
|---|---:|
| Fact table records | 45,904,641 |
| Foreign key orphans | 0 |
| Missing business identifiers | 0 |
| Negative resolution durations | 0 |

### Resolution Time Validation

| Metric | Result |
|---|---:|
| Valid resolution durations | 44,661,226 |
| Average resolution time | 500.31 hours |
| Median resolution time | 22.99 hours |

Invalid or unavailable resolution durations are excluded
from valid resolution time calculations.

### Due Date Exceptions

A total of 356 unmatched due-date references were
identified in the date audit.

These records contain the historical date 1900-01-02.

This exception is documented separately from the
validated fact-to-dimension relationships.

## 7. Complaint Data Quality

Complaint values are investigated for potentially
invalid or suspicious source content.

| Category | Distinct Values |
|---|---:|
| Placeholder values | 5 |
| Suspicious payload-like values | 43 |
| Total flagged values | 48 |

Suspicious values are treated as untrusted source data.
Their presence does not establish that an attack occurred.

The Gold layer includes a dedicated analytical table:

    gold_complaint_type_quality

This dataset supports investigation and dashboard-based
monitoring of complaint classification quality.

## 8. Analytical Dataset Validation

The aggregated Gold datasets are checked for duplicate
groups and analytical consistency.

| Dataset | Audit Status |
|---|---|
| gold_monthly_kpis | PASS |
| gold_agency_kpis | PASS |
| gold_complaint_kpis | PASS |
| gold_geographic_kpis | PASS |
| gold_resolution_distribution | PASS |
| gold_complaint_type_quality | PASS |

## 9. Automated Testing

The project includes seven automated tests using Pytest.

### Silver Tests

- Canonical schema column counts.
- Canonical transformation output.
- Closed-before-created anomaly detection.

### Gold Tests

- Execution disabled by default.
- Missing Silver source detection.
- Silver view detection.
- Read-only database access validation.

### Latest Test Results

| Test Suite | Passed | Failed |
|---|---:|---:|
| Silver | 3 | 0 |
| Gold | 4 | 0 |
| Total | 7 | 0 |

Run the tests:

```bash
python -m pytest -v
```

Python syntax validation:

```bash
python -m compileall -q src config tests
```

## 10. Data Quality Monitoring

Apache Superset provides visualization capabilities for
selected Gold data quality datasets.

The analytical monitoring layer supports:

- Complaint quality investigation.
- Invalid source value analysis.
- Request closure analysis.
- Resolution time analysis.
- Identification of analytical exceptions.

## 11. Known Limitations

- Source-level anomalies cannot always be corrected reliably.
- Quality flags identify issues but do not establish root causes.
- Automated tests cover selected critical pipeline behavior.
- Full end-to-end integration tests are not implemented.
- Continuous production monitoring and alerting are not implemented.
- Data quality results represent a processed historical snapshot.

## 12. Conclusion

The pipeline applies a transparent data quality strategy
that combines schema standardization, anomaly detection,
SQL-based auditing, and automated testing.

Rather than silently discarding problematic records,
the pipeline preserves data lineage and quality indicators
to support reliable downstream analysis.
