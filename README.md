# Healthcare Staffing Analytics — End-to-End Cloud Data Engineering Pipeline

![AWS](https://img.shields.io/badge/AWS-Cloud-FF9900)
![Lambda](https://img.shields.io/badge/Lambda-Ingestion-FF9900)
![Glue](https://img.shields.io/badge/AWS_Glue-ETL-8C4FFF)
![PySpark](https://img.shields.io/badge/PySpark-Processing-E25A1C)
![Redshift](https://img.shields.io/badge/Redshift-Data_Warehouse-4053D6)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)

![Validation](https://img.shields.io/badge/Validation-58%2F58_Passed-success)
![Records](https://img.shields.io/badge/Records-1.32M%2B-blue)
![Facilities](https://img.shields.io/badge/Facilities-14%2C564-00897B)
![CI](https://img.shields.io/badge/GitHub_Actions-CI-2088FF)

## Live Interactive Dashboard

[![Streamlit Dashboard](https://img.shields.io/badge/Streamlit-Launch_Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://healthcare-staffing-analytics.streamlit.app/)

---

## Project Overview

An end-to-end cloud data engineering and business intelligence platform that transforms healthcare staffing data into structured analytical datasets for workforce planning, facility performance assessment, and capacity utilization analysis.

The pipeline integrates AWS Lambda, Amazon S3, AWS Glue, PySpark, Amazon Redshift, and SQL to automate data ingestion, distributed processing, dimensional modeling, data quality validation, and analytical reporting.

Using Q2 2024 nursing home staffing data, the platform processes over **1.32 million facility-day records across 14,564 healthcare facilities**, supporting interactive analysis of staffing intensity, workforce composition, resident demand, and estimated occupancy.

The solution incorporates Medallion Architecture, automated validation, continuous integration, and cost-efficient dashboard deployment through validated analytical snapshots.

---

## Key Project Metrics

| Metric | Result |
|---|---:|
| Reporting Period | Q2 2024 |
| Reporting Facilities | 14,564 |
| Facility-Day Records | 1,325,324 |
| Total Resident Days | 110,554,155 |
| Total Nursing Hours | 410,623,404 |
| Nursing Hours per Resident Day | 3.71 |
| Contract Staffing Share | 7.04% |
| Estimated Occupancy | 77.77% |
| Capacity Data Coverage | 99.88% |
| Data Validation Checks | 58/58 Passed |
| Interactive Dashboard Pages | 7 |
| Medallion Architecture Layers | 3 |

---

## Business Problem

Healthcare organizations require consistent and reliable information
to evaluate workforce availability, staffing intensity, facility
capacity, and operational performance.

Large-volume healthcare staffing datasets introduce several
analytical and engineering challenges.

- Fragmented staffing, resident, and facility information.
- Inconsistent data structures and reporting granularity.
- Limited visibility into workforce composition and staffing patterns.
- Difficulty comparing operational performance across facilities and states.
- Complex relationships between staffing hours, resident demand, and facility capacity.
- Data quality issues that can affect analytical accuracy.
- Infrastructure costs associated with continuous analytical warehouse availability.

A centralized data engineering platform integrates these datasets
and establishes consistent business metrics for operational analysis
and workforce planning.

---

## Project Objectives

- Design and implement an end-to-end cloud-based data engineering pipeline.
- Automate incremental ingestion of healthcare staffing datasets.
- Implement Bronze, Silver, and Gold data processing layers.
- Perform distributed data transformation using AWS Glue and PySpark.
- Develop dimensional data models in Amazon Redshift.
- Establish automated data quality controls and KPI reconciliation.
- Analyze staffing intensity, workforce composition, and staffing trends.
- Evaluate facility capacity utilization and estimated occupancy.
- Enable state-level and facility-level performance comparisons.
- Deliver interactive business intelligence dashboards.
- Implement continuous integration using GitHub Actions.
- Reduce dashboard infrastructure requirements through validated analytical snapshots.

---

## Technology Stack

| Category | Technology | Engineering Application |
|---|---|---|
| Programming | Python | Data processing, automation, and validation |
| Query Language | SQL | Dimensional modeling and KPI development |
| Source Storage | Google Drive | Healthcare source file storage |
| Data Ingestion | AWS Lambda | Incremental data extraction |
| Data Lake | Amazon S3 | Raw and processed data storage |
| Distributed Processing | Apache Spark, PySpark | Large-scale data transformation |
| ETL | AWS Glue | Managed distributed ETL execution |
| Data Warehousing | Amazon Redshift | Dimensional models and analytical views |
| Data Architecture | Medallion Architecture | Bronze, Silver, and Gold processing layers |
| Data Modeling | Star Schema | Fact and dimension table organization |
| Data Analysis | Pandas | Data profiling and analytical validation |
| Data Quality | Python, SQL | Business rules, reconciliation, and integrity checks |
| Business Intelligence | Streamlit | Interactive analytical dashboards |
| Visualization | Plotly | Interactive charts and performance indicators |
| Version Control | Git, GitHub | Source code management |
| Continuous Integration | GitHub Actions | Automated application and code validation |

---


## Data Architecture

```mermaid
flowchart TD
    A["Google Drive - Healthcare CSV Files"]
    B["AWS Lambda - Data Ingestion"]
    C["Amazon S3 - Bronze Layer"]
    D["AWS Glue - PySpark ETL"]
    E["Amazon S3 - Silver Layer"]
    F["Amazon Redshift - Data Warehouse"]
    G["Gold Layer - Analytical SQL Views"]
    H["Validated Analytical CSV Snapshots"]
    I["Streamlit Community Cloud"]

    A --> B --> C --> D --> E --> F --> G
    G --> H --> I

    D --> Q["Data Quality and Validation"]

    J["GitHub Repository"] --> K["GitHub Actions CI"]
    J --> I

    classDef source fill:#4285F4,color:#fff
    classDef aws fill:#FF9900,color:#000
    classDef bronze fill:#CD7F32,color:#fff
    classDef silver fill:#C0C0C0,color:#000
    classDef gold fill:#FFD700,color:#000
    classDef dashboard fill:#FF4B4B,color:#fff
    classDef devops fill:#24292e,color:#fff

    class A source
    class B,D,F aws
    class C bronze
    class E silver
    class G,H gold
    class I dashboard
    class J,K devops
```

The pipeline follows a Medallion Architecture with Bronze,
Silver, and Gold layers.

The deployed Streamlit dashboard uses validated analytical
CSV snapshots rather than a live Redshift connection.

GitHub Actions provides automated continuous integration
and application validation.

**Live Dashboard:** [Healthcare Staffing Analytics](https://healthcare-staffing-analytics.streamlit.app)


### Key Business Results

| Metric | Result |
|---|---:|
| Reporting facilities | 14,564 |
| Facility-day records | 1,325,324 |
| Resident days | 110,554,155 |
| Total nursing hours | 410,623,403.86 |
| Hours per resident day | 3.7141 |
| Estimated occupancy | 77.77% |
| Contract staffing | 7.04% |
| Weekend staffing reduction | 16.65% |
| Capacity coverage | 99.88% |

### Data Validation
- Warehouse validation: 10/10 passed
- Gold-layer validation: 8/8 passed
- Redshift KPI reconciliation: 14/14 passed
- Business KPI validation: 26/26 passed

**Total: 58/58 validation checks passed.**

### Dashboard Pages
1. Executive Overview
2. State Performance
3. Facility Performance
4. Staffing Trends
5. Workforce Composition
6. Capacity and Occupancy
7. Data Quality

### Running the Dashboard

Install dependencies from the project root:

`python -m pip install -r requirements.txt`

Ensure the processed analytical CSV files and validation reports are available.

Launch the application:

`python -m streamlit run app.py`

### Documentation
The docs directory contains the architecture diagram, solution design, technology selection, data quality assessment, and data dictionary.

### Security
Credentials and sensitive configuration files must not be committed to GitHub.

### Author
Melkamu Mengistnew Teshome
## Dashboard Showcase

The interactive Healthcare Staffing Analytics dashboard
provides seven analytical views based on Q2 2024
nursing home staffing data.

### Key Business Results

| Metric | Result |
|---|---:|
| Reporting facilities | 14,564 |
| Total nursing hours | 410,623,404 |
| Resident days | 110,554,155 |
| Hours per resident day (HPRD) | 3.7141 |
| Estimated occupancy | 77.77% |
| Contract staffing | 7.04% |
| Weekend staffing reduction | 16.65% |
| Data validation checks passed | 58/58 |

### 1. Executive Overview

National-level staffing and operational KPIs.

![Executive Overview](docs/dashboard/01_executive_overview.png)

### 2. State Performance

Comparative analysis of staffing performance across states.

![State Performance](docs/dashboard/02_state_performance.png)

### 3. Facility Performance

Facility-level staffing metrics, rankings, and filtering.

![Facility Performance](docs/dashboard/03_facility_performance.png)

### 4. Staffing Trends

Temporal analysis of nursing workforce and staffing patterns.

![Staffing Trends](docs/dashboard/04_staffing_trends.png)

### 5. Workforce Composition

Analysis of employee and contract nursing workforce.

![Workforce Composition](docs/dashboard/05_workforce_composition.png)

### 6. Capacity and Occupancy

Facility utilization, occupancy, and capacity indicators.

![Capacity and Occupancy](docs/dashboard/06_capacity_and_occupancy.png)

### 7. Data Quality

Data quality indicators, warehouse validation,
and KPI reconciliation results.

![Data Quality](docs/dashboard/07_data_quality.png)

### Dashboard Data Source

The dashboard uses validated analytical CSV snapshots
rather than a live Amazon Redshift connection, allowing
reproducible demonstrations without ongoing warehouse
compute costs.

## Business Conclusions

The healthcare staffing analytics pipeline provides
actionable insights into nursing home staffing,
workforce composition, facility capacity, and
operational performance.

### Key Findings

- The analysis covers 14,564 reporting facilities
  and approximately 1.33 million facility-day records.

- Nursing facilities recorded approximately 410.62
  million nursing hours during the reporting period.

- The overall staffing intensity was approximately
  3.71 nursing hours per resident day.

- Estimated occupancy was 77.77%, providing a
  baseline for evaluating facility capacity utilization.

- Contract staffing accounted for 7.04% of reported
  nursing hours, providing insight into reliance
  on external workforce resources.

### Business Implications

- Support workforce planning and staffing allocation.
- Identify facilities requiring further staffing review.
- Evaluate facility capacity utilization.
- Monitor dependency on contract staffing.
- Support facility-level and geographic benchmarking.
- Enable evidence-based operational decision-making.

These metrics provide descriptive operational insights
and should not independently be interpreted as measures
of regulatory compliance or quality of care.
## Data Limitations

- The analysis is based on Q2 2024 healthcare data
  and does not represent current staffing conditions.

- A single reporting quarter limits the ability to
  evaluate long-term trends and seasonality.

- Results depend on the completeness and accuracy
  of the source healthcare datasets.

- Estimated occupancy depends on reported resident
  census and facility capacity information.

- Staffing hours do not independently measure
  clinical outcomes or quality of patient care.

- Aggregate metrics may conceal differences between
  individual facilities, geographic regions,
  and staffing categories.

- Contract staffing percentages do not directly
  measure workforce costs or financial performance.

- The analysis is descriptive and does not establish
  causal relationships between staffing levels
  and healthcare outcomes.

- The deployed Streamlit dashboard uses validated
  analytical CSV snapshots rather than a live
  Amazon Redshift connection.

  ## Technology Selection and Justification

### Google Drive
Selected as the source storage platform because it
provides centralized access to healthcare CSV datasets
and supports programmatic file retrieval.

### AWS Lambda
Selected for incremental data ingestion because it
provides serverless execution without requiring
dedicated server infrastructure.

### Amazon S3
Selected as the data lake storage platform because
of its scalability, durability, cost efficiency,
and integration with AWS analytics services.

### AWS Glue
Selected as a managed ETL service to reduce
infrastructure administration and support
distributed data transformation.

### PySpark
Selected to support scalable data cleansing,
transformation, aggregation, and distributed
processing of large healthcare datasets.

### Python
Selected for pipeline development, automation,
data validation, and integration with cloud services.

### Pandas
Selected for data profiling, exploratory analysis,
data quality assessment, and analytical validation.

### Amazon Redshift
Selected as the analytical data warehouse because
its columnar storage and massively parallel
processing architecture support analytical workloads.

### SQL
Selected for dimensional modeling, relational
transformations, business rule validation,
aggregation, and healthcare KPI calculations.

### Streamlit
Selected to rapidly develop interactive analytical
dashboards using Python without requiring a
separate frontend development framework.

### Plotly
Selected to provide interactive visualizations
that support filtering, exploration, and
interpretation of healthcare performance metrics.

### Git and GitHub
Selected for source code version control,
documentation, reproducibility, and collaboration.

### GitHub Actions
Selected to automate continuous integration
and application validation, improving code
reliability and maintainability.

### Medallion Architecture
Selected to separate raw, validated, and
business-ready data into Bronze, Silver,
and Gold layers.

This architecture improves data quality,
traceability, maintainability, and scalability.
