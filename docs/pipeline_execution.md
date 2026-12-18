# Pipeline Setup and Execution

## 1. Overview

This document describes the environment setup,
configuration, execution workflow, and safety
considerations for the NYC 311 Data Engineering project.

The pipeline follows a batch-oriented Medallion Architecture:

    Source -> Bronze -> Silver -> Gold -> Visualization

## 2. Prerequisites

| Requirement | Project Environment |
|---|---|
| Python | 3.14.6 |
| Java | JDK 17 |
| Apache Spark | 4.2.0 |
| Polars | 2.1.0 |
| DuckDB | 2.0.0 |
| Apache Superset | 6.0.0 |
| Cloud Storage | AWS S3 |
| Containerization | Docker |
| Version Control | Git |

Java is required for Spark-related operations.
Docker is required for the local Superset deployment.

The versions above describe the original project environment.

## 3. Clone the Repository

```bash
git clone https://github.com/nihatrza/nyc-311-data-engineering.git
cd nyc-311-data-engineering
```

## 4. Create a Virtual Environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

## 5. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Dependencies are pinned to the versions used in the
original development environment.

A fresh installation on other platforms has not yet
been independently validated.

## 6. Environment Configuration

Create a local environment file from the provided template.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux or macOS:

```bash
cp .env.example .env
```

Configure the following variables:

| Variable | Description |
|---|---|
| AWS_DEFAULT_REGION | AWS region |
| S3_BUCKET | Target S3 bucket |
| AWS_ACCESS_KEY_ID | AWS access key |
| AWS_SECRET_ACCESS_KEY | AWS secret key |
| NYC_APP_TOKEN | NYC Open Data application token |

Configuration is loaded through:

    config/settings.py

Never commit the local .env file or real credentials.

Use appropriately restricted AWS IAM permissions.
Do not use AWS root account credentials.

## 7. Pre-Execution Validation

Run the automated test suite:

```bash
python -m pytest -v
```

Expected result based on the latest development run:

    7 passed

Validate Python syntax:

```bash
python -m compileall -q src config tests
```

These checks do not require a complete production
pipeline execution.

## 8. Pipeline Execution Order

```mermaid
flowchart TD
    A["Configure Environment"]
    B["Run Automated Tests"]
    C["Bronze Ingestion"]
    D["Silver Transformation"]
    E["Silver Validation"]
    F["Gold Dimensional Modeling"]
    G["Gold KPI Generation"]
    H["Data Quality Audits"]
    I["Superset Visualization"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

## 9. Bronze Layer Execution

Relevant modules:

    src/ingestion/socrata_client.py
    src/ingestion/socrata_client_2020.py
    src/bronze/ingest_2010_2019.py
    src/bronze/ingest_2020_present.py
    src/bronze/s3_storage.py
    src/bronze/s3_storage_2020.py

Execution workflow:

1. Configure the NYC Open Data API connection.
2. Configure the target S3 bucket.
3. Extract source records in batches.
4. Serialize source records as CSV.
5. Upload raw batches to the Bronze layer.
6. Verify ingestion results.

The historical and recent datasets are processed separately.

## 10. Silver Layer Execution

Relevant modules:

    src/silver/pipeline.py
    src/silver/schema.py
    src/silver/transformations.py
    src/silver/s3_inventory.py
    src/silver/s3_reader.py
    src/silver/s3_writer.py
    src/silver/progress_tracker.py
    src/silver/spark_session.py

Execution workflow:

1. Identify available Bronze CSV batches.
2. Load the processing progress state.
3. Download the required batches.
4. Standardize source schemas.
5. Parse timestamps and generate quality flags.
6. Convert transformed data to Parquet.
7. Upload processed files to the Silver layer.
8. Update batch processing progress.
9. Validate processed data.

Polars is the primary transformation engine.
Spark is used for reading and validating Silver data.

The progress tracker supports restarting interrupted
batch processing without intentionally reprocessing
already completed batches.

## 11. Gold Layer Execution

Relevant modules:

    src/gold/database.py
    src/gold/pipeline.py
    src/gold/quality_checks.py

SQL implementation:

    sql/dimensions/gold_dimensions.sql
    sql/facts/fact_service_requests.sql
    sql/analytics/gold_kpis.sql
    sql/analytics/gold_quality_audits.sql

Execution workflow:

1. Establish the DuckDB database connection.
2. Verify the availability of the Silver source.
3. Construct dimension tables.
4. Construct the central fact table.
5. Generate aggregated KPI datasets.
6. Execute SQL-based data quality audits.
7. Validate analytical outputs.

The Gold pipeline includes safeguards against
unintentional execution and missing source data.

## 12. Notebook-Based Workflow

The original end-to-end workflow is documented in:

    notebooks/nyc_311_end_to_end_pipeline.ipynb

The notebook provides a reference for the original
development and execution process.

The modular Python and SQL files provide a more
maintainable separation of pipeline responsibilities.

Review notebook cells and module function signatures
before executing operations that modify cloud storage
or analytical databases.

Do not execute every notebook cell automatically
without reviewing its configuration and side effects.

## 13. Apache Superset Integration

Apache Superset provides the visualization layer.

The original deployment uses Docker and a separate
DuckDB database containing the six aggregated Gold
analytical datasets.

General integration workflow:

1. Start the configured Superset Docker environment.
2. Install the required DuckDB database driver.
3. Prepare a compatible analytical DuckDB database.
4. Connect Superset to the analytical database.
5. Register the six Gold KPI datasets.
6. Create charts and dashboards.

The original Superset environment uses DuckDB 1.5.6
for database compatibility.

The primary Gold database was created using DuckDB 2.0.0.
Parquet export and re-import were used to bridge
the database file compatibility difference.

Do not assume that database files created by newer
DuckDB versions can be opened by older versions.

## 14. Execution Safety

Before running the pipeline:

- Verify the target AWS account and S3 bucket.
- Review AWS IAM permissions.
- Confirm available local disk space.
- Verify the configured source datasets.
- Review execution safeguards.
- Preserve existing processing progress.
- Back up important analytical databases.
- Review SQL statements before rebuilding Gold tables.

Full pipeline execution may generate AWS storage,
request, and data transfer costs.

## 15. Expected Project Outputs

| Output | Description |
|---|---|
| Bronze | Raw CSV batches in AWS S3 |
| Silver | Standardized Parquet datasets |
| Gold | DuckDB dimensional model |
| Analytics | Six aggregated KPI datasets |
| Visualization | Apache Superset dashboard |
| Validation | SQL audits and automated test results |

## 16. Troubleshooting

| Issue | Recommended Check |
|---|---|
| Missing environment variables | Review local .env configuration |
| AWS access denied | Verify IAM permissions and credentials |
| Spark initialization failure | Verify Java and Spark configuration |
| Missing Silver source | Verify source paths and database views |
| Interrupted processing | Review the progress tracker |
| DuckDB compatibility error | Check database engine versions |
| Superset unavailable | Verify Docker and container status |
| Failed automated tests | Review pytest output |

## 17. Current Execution Scope

The project is a batch-oriented data engineering
implementation developed for local analytical workloads
and AWS-based object storage.

It does not currently include:

- Automated workflow orchestration.
- Scheduled production execution.
- Continuous integration or deployment.
- Real-time streaming.
- Production monitoring and alerting.
- A unified command-line pipeline entry point.

The documented workflow describes the existing
implementation without claiming production-level
automation or deployment capabilities.
