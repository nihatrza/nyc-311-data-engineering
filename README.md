# NYC 311 Data Engineering

An end-to-end data engineering project that processes and analyzes **45.9M+ NYC 311 Service Requests** using AWS S3, Polars, Apache Spark, Parquet, DuckDB, and Apache Superset.

The project follows the **Medallion Architecture (Bronze → Silver → Gold)** to build a scalable data lake and analytics pipeline.

## Project Overview

New York City's 311 system receives millions of service requests related to public services, infrastructure, noise, sanitation, and other urban issues.

This project transforms raw NYC 311 datasets into structured, analytics-ready data through ingestion, transformation, quality validation, dimensional modeling, and visualization.

### Key Metrics

| Metric | Result |
|---|---:|
| Total records processed | 45,904,641 |
| Raw data batches | 919 |
| Successfully uploaded batches | 909 |
| Skipped batches | 10 |
| Silver data size | 5.304 GB |
| Silver schema columns | 61 |
| Gold fact records | 45,904,641 |
| Gold analytical datasets | 6 |

## Architecture

```text
                 NYC Open Data
                       |
                       v
              Socrata API Ingestion
                       |
                       v
                AWS S3 - BRONZE
                 Raw CSV Batches
                       |
                       v
              POLARS - SILVER
          Cleaning & Transformation
             Data Quality Flags
                       |
                       v
                AWS S3 - SILVER
                 Parquet Files
                       |
                       v
               DUCKDB - GOLD
          Dimensional Data Modeling
             Fact & Dimension Tables
                       |
                       v
              APACHE SUPERSET
             Analytics Dashboard
```

## Technology Stack

| Category | Technologies |
|---|---|
| Data Source | NYC Open Data, Socrata API |
| Programming | Python |
| Ingestion | Requests, Socrata API |
| Cloud Storage | AWS S3 |
| Data Processing | Polars, Apache Spark |
| Storage Format | Apache Parquet |
| Data Warehouse | DuckDB |
| Visualization | Apache Superset |
| Containerization | Docker |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Medallion Architecture

### 1. Bronze Layer

The Bronze layer stores raw data extracted from NYC Open Data.

- Extracts data through the Socrata API.
- Processes two historical datasets:
  - 2010–2019: `76ig-c548`
  - 2020–Present: `erm2-nwe9`
- Uploads raw CSV batches to AWS S3.
- Uses separate ingestion modules for each dataset.
- Supports progress tracking and restartable ingestion.

### 2. Silver Layer

The Silver layer transforms raw data into a consistent analytical format.

- Uses Polars for batch transformations.
- Reads and processes CSV batches.
- Standardizes date and timestamp columns.
- Handles missing and invalid values.
- Creates derived columns and data quality flags.
- Converts transformed data into Parquet.
- Stores processed data in AWS S3.

**Silver output:**

- 45.9M+ records
- 61 canonical columns
- 5.304 GB of Parquet data

### 3. Gold Layer

The Gold layer builds an analytical data model using DuckDB.

**Fact table**

- `fact_service_requests`

**Dimension tables**

- `dim_date`
- `dim_agency`
- `dim_complaint_type`
- `dim_location`
- `dim_status`

**Analytical tables**

- `gold_monthly_kpis`
- `gold_agency_kpis`
- `gold_complaint_kpis`
- `gold_geographic_kpis`
- `gold_resolution_distribution`
- `gold_complaint_type_quality`

The Gold layer is designed to support analytical queries and dashboard reporting.

## Data Quality & Validation

Data quality checks are performed during transformation and analytical modeling.

| Quality Check | Result |
|---|---:|
| Missing unique keys | 0 |
| Negative resolution durations | 0 |
| Foreign key orphans | 0 |
| Closed-before-created records | 284,467 |
| Placeholder closed dates | 5,917 |
| Future closed-date anomalies | 10 |

These checks help identify inconsistencies without silently treating every source record as valid.

## Dashboard

Apache Superset is used to visualize the Gold analytical datasets.

The dashboard focuses on:

- Service request trends over time
- Monthly requests by borough
- Complaint categories
- Agency performance
- Resolution time analysis
- Data quality monitoring

> Dashboard screenshots will be available in `dashboards/screenshots/`.

## Repository Structure

```text
nyc-311-data-engineering/
│
├── config/
│   └── settings.py
│
├── dashboards/
│   ├── screenshots/
│   └── superset/
│
├── docs/
│
├── notebooks/
│   └── nyc_311_end_to_end_pipeline.ipynb
│
├── sql/
│   ├── analytics/
│   │   ├── gold_kpis.sql
│   │   └── gold_quality_audits.sql
│   ├── dimensions/
│   │   └── gold_dimensions.sql
│   └── facts/
│       └── fact_service_requests.sql
│
├── src/
│   ├── ingestion/
│   ├── bronze/
│   ├── silver/
│   └── gold/
│
├── tests/
│   ├── test_gold.py
│   └── test_silver.py
│
├── .gitignore
├── LICENSE
└── README.md
```

## Testing

The project includes automated tests for critical pipeline behavior.

Run the test suite:

```bash
python -m pytest -v
```

Current test coverage includes:

- Silver schema validation
- Silver transformation behavior
- Date quality flag validation
- Gold pipeline execution safeguards
- Missing Silver source detection
- Database access validation

**Latest test result:** `7 passed`

Python syntax validation:

```bash
python -m compileall -q src config tests
```

## Configuration & Execution

1. Clone the repository:

```bash
git clone https://github.com/nihatrza/nyc-311-data-engineering.git
cd nyc-311-data-engineering
```

2. Configure the required environment variables locally using your own AWS credentials and project settings.
3. Review `config/settings.py` and the relevant pipeline modules before execution.
4. Run the automated tests before executing pipeline operations.

> **Important:** Pipeline execution is disabled by default in the relevant processing modules to prevent accidental cloud writes or database modifications. AWS credentials and access to the required source data are needed for a full pipeline run.

## Data Sources

- NYC 311 Service Requests (2010–2019)
- NYC 311 Service Requests (2020–Present)

## Author

**Nihat Rzaguluzada**

Information Technology Student | Aspiring Data Engineer

- GitHub: [@nihatrza](https://github.com/nihatrza)
- LinkedIn: Nihat Rzaguluzada

Built as a hands-on Data Engineering project focused on large-scale data processing, cloud storage, data quality, dimensional modeling, and analytics.
