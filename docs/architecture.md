# System Architecture

## 1. Overview

The NYC 311 Data Engineering project implements a batch-oriented
data pipeline based on the Medallion Architecture.

The pipeline processes 45,904,641 service requests and transforms
raw source data into analytics-ready datasets.

## 2. Architecture Diagram

```mermaid
flowchart TD
    A["NYC Open Data - 2010-2019"]
    B["NYC Open Data - 2020-Present"]
    C["Socrata API"]
    D["Python Ingestion"]
    E["AWS S3 - Bronze / CSV"]
    F["Polars Transformation"]
    G["Data Quality Validation"]
    H["AWS S3 - Silver / Parquet"]
    I["Apache Spark - Reading and Validation"]
    J["DuckDB - Gold Layer"]
    K["Fact and Dimension Tables"]
    L["Aggregated KPI Tables"]
    M["Apache Superset"]

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    J --> K
    K --> L
    L --> M

    style E fill:#CD7F32,color:#fff
    style H fill:#C0C0C0,color:#000
    style J fill:#FFD700,color:#000
    style M fill:#F5C518,color:#000
```

## 3. Architecture Components

| Component | Technology | Responsibility |
|---|---|---|
| Data Source | NYC Open Data | Public service request records |
| API | Socrata | Source data extraction |
| Ingestion | Python, Requests | Batch extraction |
| Object Storage | AWS S3 | Bronze and Silver storage |
| Transformation | Polars | Data cleaning and standardization |
| Distributed Processing | Apache Spark | Silver data reading and validation |
| File Format | Apache Parquet | Columnar data storage |
| Analytical Database | DuckDB | Dimensional modeling and aggregation |
| Visualization | Apache Superset | Interactive analytics |
| Containerization | Docker | Superset deployment |
| Testing | Pytest | Automated validation |

## 4. Bronze Layer

The Bronze layer preserves raw source data in CSV format.

Responsibilities:

- Extract records from the Socrata API.
- Process historical and recent datasets separately.
- Store raw CSV batches in AWS S3.
- Preserve source-level data for downstream processing.
- Support batch-oriented ingestion.

### Source Datasets

| Dataset | Identifier | Records |
|---|---|---:|
| 2010-2019 | 76ig-c548 | 22,613,917 |
| 2020-Present | erm2-nwe9 | 23,290,724 |
| Total | - | 45,904,641 |

Record counts represent the processed project snapshot,
not the current live API totals.

## 5. Silver Layer

The Silver layer standardizes the raw datasets using Polars.

Responsibilities:

- Schema harmonization.
- Timestamp parsing.
- Missing column handling.
- Data quality flag generation.
- Invalid date detection.
- Derived column generation.
- Parquet serialization.
- Year-based partitioning.
- Batch progress tracking.

### Processing Results

| Metric | Value |
|---|---:|
| Records | 45,904,641 |
| Canonical columns | 61 |
| Total batches | 919 |
| Uploaded batches | 909 |
| Skipped batches | 10 |
| Processing errors | 0 |
| Processing duration | 67.92 minutes |
| Parquet storage size | 5.304 GB |

Apache Spark is used for reading and validating Silver data.
Polars is the primary Silver transformation engine.

## 6. Gold Layer

The Gold layer uses DuckDB to construct an analytical data model.

Responsibilities:

- Create fact and dimension tables.
- Implement dimensional modeling.
- Calculate resolution metrics.
- Validate referential integrity.
- Generate aggregated analytical datasets.
- Prepare data for dashboard consumption.

The Gold layer contains:

- One fact table.
- Five dimension tables.
- Six analytical KPI tables.

## 7. Visualization Layer

Apache Superset provides the analytical presentation layer.

Superset consumes aggregated Gold datasets rather than
querying the complete raw dataset for every visualization.

Docker provides the local Superset environment.

## 8. Technology Selection Rationale

### AWS S3

Selected for durable object storage and separation
between raw and processed datasets.

### Polars

Selected for efficient local batch processing,
columnar operations, and memory-efficient transformations.

### Apache Parquet

Selected for columnar storage, compression,
and analytical query efficiency.

### Apache Spark

Used for reading and validating processed data
through a distributed processing framework.

### DuckDB

Selected for embedded analytical processing,
SQL-based transformations, and local OLAP workloads.

### Apache Superset

Selected for interactive dashboards and SQL-based
business intelligence capabilities.

## 9. Reliability and Safety

The project incorporates:

- Modular pipeline components.
- Batch progress tracking.
- Data quality flags.
- Environment-based configuration.
- SQL-based validation.
- Automated tests.
- Execution safeguards against accidental processing.

## 10. Architectural Limitations

The current implementation is designed for batch processing.

- No real-time streaming infrastructure.
- No automated workflow orchestration.
- No incremental production scheduling.
- Superset is deployed locally.
- Processing performance depends on available hardware.
- Production monitoring and alerting are not implemented.

These limitations define the current project scope
and provide opportunities for future improvements.
