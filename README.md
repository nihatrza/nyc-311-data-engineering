# 🏙️ NYC 311 — End-to-End Data Engineering & Analytics

### 45.9M+ Service Requests · Medallion Architecture · Cloud-Hosted BI Dashboard

*From raw NYC Open Data to interactive analytics: Socrata API → AWS S3 → Polars → DuckDB → Apache Superset*

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![AWS S3](https://img.shields.io/badge/AWS_S3-569A31?style=for-the-badge&logo=amazons3&logoColor=white)
![Polars](https://img.shields.io/badge/Polars-CD792C?style=for-the-badge&logo=polars&logoColor=white)
![Apache Spark](https://img.shields.io/badge/Apache_Spark-E25A1C?style=for-the-badge&logo=apachespark&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?style=for-the-badge&logo=duckdb&logoColor=black)
![Apache Superset](https://img.shields.io/badge/Apache_Superset-20A6C9?style=for-the-badge&logo=apachesuperset&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

![Oracle Cloud](https://img.shields.io/badge/Oracle_Cloud-F80000?style=for-the-badge&logo=oracle&logoColor=white)
![Tailscale](https://img.shields.io/badge/Tailscale-242424?style=for-the-badge&logo=tailscale&logoColor=white)

![Records](https://img.shields.io/badge/Records-45.9M%2B-success?style=flat-square)
![Storage](https://img.shields.io/badge/Storage_Reduction-81.5%25-blue?style=flat-square)
![Charts](https://img.shields.io/badge/Charts-17-FFD700?style=flat-square)
![Tests](https://img.shields.io/badge/Tests-7%2F7-success?style=flat-square)

[![Live Dashboard](https://img.shields.io/badge/Live_Dashboard-View_Analytics-FFD700?style=for-the-badge)](https://nyc311-analytics.tail5582d5.ts.net/superset/dashboard/nyc-311-analytics/?standalone=1)

[Overview](#-project-overview) • [Architecture](#-architecture) • [ETL](#-pipeline-logic-etl) • [Data Quality](#-data-quality) • [Dashboard](#-dashboard) • [Deployment](#-cloud-deployment) • [Quick Start](#-getting-started)

An end-to-end batch data engineering project that transforms **45.9 million NYC 311 service requests** into an analytics-ready data warehouse using a Medallion Architecture.

The project covers API ingestion, cloud object storage, schema standardization, large-scale data transformation, data quality validation, dimensional modeling, analytical SQL, and business intelligence.

---

## 📑 Table of Contents

- [Live Interactive Dashboard](#-live-interactive-dashboard)
- [Dashboard Preview](#-dashboard-preview)
- [Project Overview](#-project-overview)
- [Key Metrics](#-key-metrics)
- [Architecture](#-architecture)
- [Technology Stack](#-technology-stack)
- [Data Sources](#-data-sources)
- [Pipeline Logic (ETL)](#-pipeline-logic-etl)
- [Data Pipeline](#-data-pipeline)
- [Dimensional Data Model](#-dimensional-data-model)
- [Data Quality](#-data-quality)
- [Analytics Layer](#-analytics-layer)
- [Dashboard](#-dashboard)
- [Cloud Deployment](#-cloud-deployment)
- [Repository Structure](#-repository-structure)
- [Getting Started](#-getting-started)
- [Testing](#-testing)
- [Engineering Challenges & Solutions](#-engineering-challenges--solutions)
- [Technical Decisions](#-technical-decisions)
- [Limitations and Future Improvements](#-limitations-and-future-improvements)
- [Documentation](#-documentation)
- [Author](#-author)
- [License](#-license)

---

## 🌐 Live Interactive Dashboard

[Open the interactive dashboard](https://nyc311-analytics.tail5582d5.ts.net/superset/dashboard/nyc-311-analytics/?standalone=1)

Explore 45.9 million NYC 311 service requests through an interactive Apache Superset dashboard featuring 17 analytical visualizations.

- **Hosting:** Oracle Cloud Infrastructure
- **Visualization:** Apache Superset
- **Analytics Database:** DuckDB
- **Public HTTPS Access:** Tailscale Funnel (HTTPS)
- **Authentication:** No login required for dashboard viewers.

---

## 🎬 Dashboard Preview

![Dashboard Overview](dashboards/screenshots/01_dashboard_overview.png)

---

## 🎯 Project Overview

NYC 311 is New York City's non-emergency service request system, covering complaints and requests related to housing, transportation, sanitation, noise, infrastructure, and other public services.

This project consolidates two historical and contemporary NYC Open Data datasets into a unified analytical platform.

### Project Objectives

- Ingest large-scale public data through the Socrata API.
- Store raw data in AWS S3.
- Standardize heterogeneous source schemas.
- Process millions of records using memory-efficient transformations.
- Implement checkpoint-based batch processing.
- Detect and handle data quality anomalies.
- Build a dimensional analytical warehouse.
- Generate reusable analytical datasets.
- Visualize service request patterns through Apache Superset.

---

## 📌 Key Metrics

| Metric | Result |
|---|---:|
| Total service requests | **45,904,641** |
| Historical records (2010–2019) | 22,613,917 |
| Contemporary records (2020–present snapshot) | 23,290,724 |
| Raw CSV storage | ~28.73 GB |
| Silver Parquet storage | ~5.30 GB |
| Approximate storage reduction | 81.5% |
| Total source batches | 919 |
| Successfully uploaded Silver batches | 909 |
| Skipped Silver batches | 10 |
| Silver processing errors | 0 |
| Silver processing duration | 67.92 minutes |
| Standardized Silver columns | 61 |
| Fact tables | 1 |
| Dimension tables | 5 |
| Analytical Gold tables | 6 |
| Dashboard charts | 17 |
| Automated tests passed | 7/7 |

All figures represent the processed project snapshot rather than live NYC Open Data totals.

---

## 🏗️ Architecture

The project follows a three-layer Medallion Architecture, separating raw ingestion, standardized processing, and analytical consumption.

```mermaid
flowchart TD
    A["NYC Open Data<br/>Socrata API"]

    A --> B["Python / Requests<br/>Batch Ingestion"]

    subgraph Bronze["Bronze Layer"]
        C["AWS S3<br/>Raw CSV Files"]
    end

    subgraph Silver["Silver Layer"]
        D["Polars<br/>Schema Standardization"]
        E["Data Quality Validation"]
        F["AWS S3<br/>Partitioned Parquet"]
        G["Apache Spark<br/>Reading and Validation"]
    end

    subgraph Gold["Gold Layer"]
        H["DuckDB"]
        I["Fact and Dimension Tables"]
        J["Analytical KPI Tables"]
    end

    subgraph BI["Business Intelligence"]
        K["Apache Superset"]
        L["Interactive Dashboard"]
    end

    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    H --> I
    I --> J
    J --> K
    K --> L

    style C fill:#CD7F32,color:#fff
    style F fill:#C0C0C0,color:#000
    style H fill:#FFD700,color:#000
    style K fill:#20A6C9,color:#fff
```

Detailed architecture: [Architecture Documentation](docs/architecture.md)

---

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| Python | Pipeline development and automation |
| Requests | Socrata API communication |
| Boto3 | AWS S3 integration |
| AWS S3 | Bronze and Silver object storage |
| Polars | Large-scale data transformation |
| Apache Spark | Silver data reading and validation |
| Apache Parquet | Compressed columnar storage |
| DuckDB | Analytical data warehouse |
| SQL | Dimensional modeling and analytics |
| Apache Superset | Business intelligence |
| Docker | Local and cloud Superset deployment |
| Oracle Cloud Infrastructure | ARM64 dashboard hosting |
| Tailscale Funnel | Public HTTPS dashboard access |
| PostgreSQL | Superset metadata database |
| Redis | Superset caching infrastructure |
| Pytest | Automated testing |
| Jupyter Notebook | Exploratory development and validation |
| Git & GitHub | Version control and documentation |

---

## 📦 Data Sources

The project uses publicly available datasets from NYC Open Data.

| Dataset | Dataset ID | Records | Source Columns |
|---|---|---:|---:|
| 311 Service Requests from 2010 to 2019 | 76ig-c548 | 22,613,917 | 44 |
| 311 Service Requests from 2020 to Present | erm2-nwe9 | 23,290,724 | 48 |

- [Historical Dataset — 2010–2019](https://data.cityofnewyork.us/d/76ig-c548)
- [Contemporary Dataset — 2020 to Present](https://data.cityofnewyork.us/d/erm2-nwe9)
- [Socrata API Documentation](https://dev.socrata.com/)

The source datasets contain differences in schema and field availability. These differences are addressed during Silver-layer standardization.

---

## ⚙️ Pipeline Logic (ETL)

```mermaid
flowchart TD
    A([Start]) --> B["Extract: Socrata API / Python Requests"]
    B --> C["Bronze: Raw CSV on AWS S3"]
    C --> D["Transform: Polars batch processing"]
    D --> E["Schema alignment, timestamp parsing and quality flags"]
    E --> F["Silver: Year-partitioned Parquet on S3"]
    F --> G["Save batch progress / resume checkpoints"]
    G --> H{"More batches?"}
    H -->|Yes| D
    H -->|No| I["Load: DuckDB Gold warehouse"]
    F --> V["Spark: Silver reading and validation"]
    I --> J["Fact table + 5 dimensions"]
    J --> K["6 analytical KPI tables"]
    K --> L["Superset-compatible DuckDB database"]
    L --> M["Apache Superset: 17 charts"]
    M --> N([Analytics ready])
```

| Stage | Logic | Output |
|---|---|---|
| Extract | Batch ingestion from two Socrata datasets | Raw CSV objects |
| Transform | Schema standardization, quality flags and timestamp handling | 61-column Silver dataset |
| Persist | Parquet serialization, year partitioning and progress tracking | Restartable Silver processing |
| Validate | Spark reads and data quality checks | Validated analytical inputs |
| Load | DuckDB dimensional modeling and KPI aggregation | Fact, dimensions and six KPI tables |
| Serve | Compatible DuckDB database and Superset | Interactive BI dashboard |

This is a batch snapshot pipeline, not a continuously scheduled or streaming workflow. The diagram summarizes logical stages rather than a single executable orchestrator.

---

## 🔄 Data Pipeline

### Bronze Layer — Raw Ingestion

The Bronze layer preserves source data before transformation.

Key responsibilities:

- Socrata API integration.
- Batch-based data extraction.
- Separate ingestion workflows for both datasets.
- Raw CSV serialization.
- AWS S3 object storage.
- Preservation of source-level records.

### Silver Layer — Standardization and Transformation

The Silver layer converts heterogeneous raw datasets into a consistent analytical schema.

Key responsibilities:

- Schema alignment across source datasets.
- Data type conversion.
- Timestamp parsing.
- Missing-value handling.
- Data quality flag generation.
- Invalid timestamp handling.
- Batch progress tracking.
- Parquet serialization.
- Partitioning by creation year.

The resulting Silver dataset contains **45,904,641 records and 61 standardized columns**.

### Storage Optimization

| Layer | Storage Format | Approximate Size |
|---|---|---:|
| Bronze | CSV | 28.73 GB |
| Silver | Parquet | 5.30 GB |

The transition from CSV to Parquet achieved an approximate **81.5% storage reduction**, while enabling efficient column-oriented analytical reads.

### Gold Layer — Analytical Warehouse

The Gold layer transforms standardized records into business-oriented analytical structures.

Key responsibilities:

- Dimensional modeling.
- Fact table construction.
- Surrogate key relationships.
- Resolution-time calculations.
- Referential integrity validation.
- Analytical aggregations.
- KPI generation.
- Dashboard-ready datasets.

DuckDB provides the analytical execution engine for this layer.

---

## 🗄️ Dimensional Data Model

The Gold warehouse follows a star-schema design.

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_SERVICE_REQUESTS : date
    DIM_AGENCY ||--o{ FACT_SERVICE_REQUESTS : agency
    DIM_COMPLAINT_TYPE ||--o{ FACT_SERVICE_REQUESTS : complaint
    DIM_LOCATION ||--o{ FACT_SERVICE_REQUESTS : location
    DIM_STATUS ||--o{ FACT_SERVICE_REQUESTS : status
```

### Warehouse Tables

| Table | Type | Records |
|---|---|---:|
| fact_service_requests | Fact | 45,904,641 |
| dim_date | Dimension | 9,856 |
| dim_agency | Dimension | 1,888 |
| dim_complaint_type | Dimension | 27,982 |
| dim_location | Dimension | 6,650 |
| dim_status | Dimension | 13 |

The fact table represents individual service requests, while dimension tables provide descriptive analytical context.

Detailed model: [Data Model Documentation](docs/data_model.md)

---

## 🛡️ Data Quality

Data quality validation is implemented across the Silver and Gold layers.

### Quality Controls

- Unique key completeness.
- Timestamp parsing validation.
- Placeholder date detection.
- Future timestamp anomaly detection.
- Chronological consistency checks.
- Resolution duration validation.
- Referential integrity checks.
- Analytical aggregation validation.
- Suspicious complaint value detection.

### Audit Results

| Quality Indicator | Result |
|---|---:|
| Missing unique keys | 0 |
| Placeholder closed dates | 5,917 |
| Closed-before-created records | 284,467 |
| Future closed-date anomalies | 10 |
| Negative Gold resolution durations | 0 |
| Audited foreign key orphans | 0 |
| Unmatched due-date references | 356 |
| Suspicious complaint values | 48 |

Quality indicators may overlap and should not be interpreted as mutually exclusive record counts.

Invalid timestamps and inconsistent durations are handled through explicit quality rules rather than silently treating them as valid analytical values.

Detailed audit methodology: [Data Quality Documentation](docs/data_quality.md)

---

## 📈 Analytics Layer

Six analytical tables support dashboard queries without requiring every visualization to aggregate the complete fact table.

| Analytical Table | Records | Purpose |
|---|---:|---|
| gold_monthly_kpis | 1,347 | Monthly request trends |
| gold_complaint_kpis | 471 | Complaint analysis |
| gold_agency_kpis | 1,888 | Agency performance |
| gold_resolution_distribution | 56 | Resolution-time distribution |
| gold_geographic_kpis | 5,932 | Geographic analysis |
| gold_complaint_type_quality | 48 | Complaint data quality |

### Selected Analytical Results

| KPI | Value |
|---|---:|
| Total service requests | 45,904,641 |
| Requests with valid resolution durations | 44,661,226 |
| Average resolution time | 500.31 hours |
| Median resolution time | 22.99 hours |

The substantial difference between average and median resolution times indicates a right-skewed distribution influenced by long-running service requests.

---

## 📊 Dashboard

The Apache Superset dashboard contains 17 charts organized into seven analytical sections.

### 1. Dashboard Overview

High-level indicators summarizing service request volume and operational performance.

![Dashboard Overview](dashboards/screenshots/01_dashboard_overview.png)

### 2. Request Trends

Historical request patterns, monthly activity, and borough-level trends.

![Request Trends](dashboards/screenshots/02_request_trends.png)

### 3. Complaint Analysis

Analysis of complaint categories and their contribution to overall request volume.

![Complaint Analysis](dashboards/screenshots/03_complaint_analysis.png)

### 4. Agency Performance

Comparison of service request activity across responsible agencies.

![Agency Performance](dashboards/screenshots/04_agency_performance.png)

### 5. Geographic Distribution

Geographic patterns and borough-level service request distribution.

![Geographic Distribution](dashboards/screenshots/05_geographic_distribution.png)

### 6. Resolution Analysis

Analysis of service request resolution durations and distribution patterns.

![Resolution Analysis](dashboards/screenshots/06_resolution_analysis.png)

### 7. Data Quality

Monitoring of suspicious complaint values and data quality audit results.

![Data Quality](dashboards/screenshots/07_data_quality.png)

### Dashboard Export

The Superset dashboard configuration is available as an export archive:

[Download Superset Dashboard Export](dashboards/superset/nyc311_dashboard.zip)

The archive contains dashboard configuration assets. The underlying analytical database must be prepared separately before the dashboard can be used.

---

## ☁️ Cloud Deployment

The dashboard has been migrated to an Oracle Cloud ARM64 VM using Docker Compose. Only the six analytical Gold tables are needed by the dashboard runtime; the complete fact warehouse remains separate.

```mermaid
flowchart TD
    A["Public browser"] -->|HTTPS| B["Tailscale Funnel"]
    subgraph OCI["Oracle Cloud ARM64 VM"]
        B --> C["Apache Superset 6.0.0 / localhost:8088"]
        C --> D[("DuckDB: six Gold KPI tables")]
        C --> E[("PostgreSQL: metadata")]
        C --> F[("Redis: cache and rate limiting")]
    end
```

- Dashboard-specific public role with anonymous viewing and restricted administrative access.
- Superset bound to localhost; public HTTPS traffic is forwarded through Tailscale Funnel.
- Redis-backed rate limiting and caching configured.
- DuckDB analytical database mounted read-only.
- Stable hostname while the VM, tailnet and Funnel remain available.

The deployment is a portfolio demonstration, not a production availability or security guarantee. Full load testing and independent security validation have not been completed.

---

## 📁 Repository Structure

```text
nyc-311-data-engineering/
|
|-- config/
|   |-- __init__.py
|   `-- settings.py
|
|-- dashboards/
|   |-- screenshots/
|   `-- superset/
|       `-- nyc311_dashboard.zip
|
|-- docs/
|   |-- architecture.md
|   |-- data_model.md
|   |-- data_quality.md
|   `-- pipeline_execution.md
|
|-- notebooks/
|   `-- nyc_311_end_to_end_pipeline.ipynb
|
|-- sql/
|   |-- analytics/
|   |-- dimensions/
|   `-- facts/
|
|-- src/
|   |-- bronze/
|   |-- gold/
|   |-- ingestion/
|   `-- silver/
|
|-- tests/
|   |-- test_gold.py
|   `-- test_silver.py
|
|-- .env.example
|-- .gitignore
|-- requirements.txt
|-- LICENSE
`-- README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python environment compatible with the listed dependencies.
- AWS account and S3 bucket.
- NYC Open Data application token.
- Java environment for Apache Spark operations.
- Docker for local Apache Superset deployment.

### 1. Clone the Repository

```bash
git clone https://github.com/nihatrza/nyc-311-data-engineering.git
cd nyc-311-data-engineering
```

### 2. Create a Virtual Environment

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

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a local `.env` file from `.env.example`.

```env
AWS_DEFAULT_REGION=eu-north-1
S3_BUCKET=your-s3-bucket-name
AWS_ACCESS_KEY_ID=your-aws-access-key-id
AWS_SECRET_ACCESS_KEY=your-aws-secret-access-key
NYC_APP_TOKEN=your-nyc-open-data-app-token
```

Never commit actual credentials to version control.

### 5. Execute the Pipeline

The repository provides modular pipeline components, SQL scripts, and a development notebook.

Follow the [Pipeline Execution Guide](docs/pipeline_execution.md) for execution order, configuration requirements, and safety considerations.

Full-scale execution requires appropriate AWS permissions, storage capacity, and sufficient processing resources. AWS operations may incur charges.

---

## 🧪 Testing

Automated tests validate selected transformation, schema, database, and execution-safety behaviors.

```bash
python -m pytest tests/ -v
```

### Test Results

| Test Module | Passed |
|---|---:|
| Silver Layer | 3 |
| Gold Layer | 4 |
| Total | 7 |

Additional Python syntax validation:

```bash
python -m compileall -q src config tests
```

The automated tests are focused unit and safety tests rather than full-scale integration tests.

---

## 🧩 Engineering Challenges & Solutions

| Challenge | Implemented approach |
|---|---|
| Processing 45.9M records | Polars batch transformations |
| Large raw storage footprint | Parquet storage with 81.5% approximate reduction |
| Different source schemas | Unified 61-column Silver schema |
| Interrupted processing | Batch progress tracking and checkpoints |
| Invalid timestamps | Explicit data quality flags and duration rules |
| Dashboard query workload | Six pre-aggregated analytical tables |
| DuckDB file-version incompatibility | Separate Superset-compatible database |
| Restricted cloud ingress | Outbound Tailscale Funnel |
| Temporary public URLs | Stable Tailscale hostname |

---

## 🧠 Technical Decisions

| Decision | Rationale |
|---|---|
| Medallion Architecture | Separation of raw, standardized, and analytical data |
| AWS S3 | Durable object storage and separation of storage from compute |
| Batch Processing | Appropriate for the historical snapshot workload |
| Polars | Memory-efficient columnar transformations |
| Parquet | Compression and efficient analytical reads |
| Year-based Partitioning | Improved organization and selective data access |
| Progress Tracking | Restartable Silver batch processing |
| DuckDB | Embedded analytical SQL without a dedicated warehouse server |
| Star Schema | Consistent dimensional analysis |
| Pre-aggregated KPI Tables | Reduced dashboard query workload |
| Apache Superset | Open-source business intelligence |
| Docker | Isolated local and cloud BI deployment |
| Tailscale Funnel | Public HTTPS access without opening a Superset inbound port |
| Environment Variables | Separation of credentials from source code |

A separate DuckDB database compatible with the Superset container runtime was created from exported Gold analytical tables to address database file-version compatibility.

---

## 🗺️ Limitations and Future Improvements

### Current Limitations

- The project processes a batch snapshot rather than a live data stream.
- Pipeline execution is not managed by a centralized orchestrator.
- Cloud dashboard availability depends on the VM and Tailscale service.
- Full-scale integration tests are not included.
- A fresh-environment installation has not been independently validated.
- Raw datasets and database files are excluded from version control.
- Cloud dashboard migration was completed; full independent security and load testing remain outstanding.
- The development notebook requires appropriate local resources and configuration.

### Completed Deployment Milestones

- [x] Cloud-hosted Superset dashboard
- [x] Dashboard migration to a separate Superset environment
- [x] Public HTTPS Funnel configuration

### Future Improvements

- Incremental ingestion and watermark-based processing.
- Apache Airflow orchestration.
- Automated data quality reporting.
- CI/CD integration using GitHub Actions.
- Infrastructure as Code using Terraform.
- Centralized logging and pipeline monitoring.
- Data lineage and metadata management.
- Deployment automation and availability monitoring.
- Expanded integration and performance testing.

---

## 📚 Documentation

| Document | Description |
|---|---|
| [Architecture](docs/architecture.md) | System architecture and design decisions |
| [Data Model](docs/data_model.md) | Fact tables, dimensions, and analytical relationships |
| [Data Quality](docs/data_quality.md) | Validation rules and audit methodology |
| [Pipeline Execution](docs/pipeline_execution.md) | Configuration and execution workflow |
| [Development Notebook](notebooks/nyc_311_end_to_end_pipeline.ipynb) | Exploratory development and pipeline validation |

---

## 👤 Author

**Nihat Rzaguluzada**

Information Technology Student | Aspiring Data Engineer

- [GitHub](https://github.com/nihatrza)
- [LinkedIn](https://www.linkedin.com/in/nihat-rzaguluzada/)

---

## 📄 License

See the [LICENSE](LICENSE) file for licensing information.

Source data is provided by NYC Open Data and remains subject to its applicable terms.

---

<p align="center">
  Built with Python, AWS S3, Polars, DuckDB and Apache Superset.
</p>
