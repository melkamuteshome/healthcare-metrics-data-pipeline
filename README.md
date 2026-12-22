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

An end-to-end AWS data engineering pipeline that processes **1.33 million facility-day records** across **14,564 nursing homes** to analyze staffing levels, workforce composition, facility capacity, and estimated occupancy for Q2 2024.

The pipeline integrates AWS Lambda for incremental data ingestion, Amazon S3 for data lake storage, AWS Glue and PySpark for distributed data transformation, and Amazon Redshift for dimensional modeling and analytical reporting.

Data quality is verified through **58 successful validation checks**, including source-to-target reconciliation and business rule validation.

A seven-page interactive Streamlit dashboard delivers healthcare workforce analytics using validated analytical snapshots, reducing dependency on active data warehouse infrastructure and supporting cost-efficient dashboard hosting.
## Key Project Metrics

| Metric | Q2 2024 result |
|---|---:|
| Reporting facilities | 14,564 |
| Facility-day records | 1,325,324 |
| Resident days | 110,554,155 |
| Nursing hours | 410,623,403.86 |
| Nursing hours per resident day | 3.71 |
| Contract share of nursing hours | 7.04% |
| Reported weekend staffing reduction | 16.65% |
| Estimated occupancy | 77.77% |
| Capacity data coverage | 99.88% |
| Validation checks passed | 58 of 58 |

## Business Questions

- How does staffing intensity vary across facilities and states after accounting for resident days?
- Which facilities rely most heavily on contract nursing hours?
- Where do weekend staffing patterns warrant closer review?
- How complete are the capacity records behind occupancy estimates?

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

## Pipeline Design & Technology Stack

| Stage | Tools | Design decision |
|---|---|---|
| Ingestion | Google Drive, AWS Lambda | Retrieve CSV files incrementally without maintaining an ingestion server. |
| Bronze | Amazon S3 | Retain source files separately so transformed records can be traced back to the inputs. |
| Silver | AWS Glue, PySpark, S3 | Clean and standardize records before loading the warehouse. |
| Warehouse | Amazon Redshift, SQL | Organize measures and dimensions for comparisons across dates and facilities. |
| Gold | Redshift SQL views | Centralize KPI calculations so multiple dashboard pages use consistent definitions. |
| Validation | Python, Pandas, SQL | Profile inputs and reconcile warehouse aggregates with reported metrics. |
| Reporting | Streamlit, Plotly | Serve validated snapshots independently of warehouse uptime. New data requires a snapshot refresh. |
| Continuous integration | Git, GitHub Actions | Run automated application checks when the workflow is triggered. |

## Data Quality & KPI Reconciliation

| Validation stage | Checks passed |
|---|---:|
| Warehouse validation | 10 of 10 |
| Gold-layer validation | 8 of 8 |
| Redshift KPI reconciliation | 14 of 14 |
| Business KPI validation | 26 of 26 |
| **Total** | **58 of 58** |

**Staffing intensity.** Dividing total nursing hours by total resident days gives 3.71 nursing hours per resident day. This calculation weights facilities by resident days, so a small facility and a large one contribute in proportion to their resident populations.

**Workforce mix.** Contract staff supplied 7.04% of reported nursing hours. This measures hours worked. Estimating contract labor costs would also require pay rates.

**Capacity.** Read the occupancy estimate alongside capacity coverage. When comparing individual facilities, check the underlying census and capacity records before interpreting differences.

## Dashboard Showcase

[Explore the interactive dashboard](https://healthcare-staffing-analytics.streamlit.app/) or expand a page below to preview it.


<details>
<summary>1. Executive Overview</summary>

Review national staffing and occupancy indicators.

![Executive Overview dashboard](docs/dashboard/01_executive_overview.png)

</details>

<details>
<summary>2. State Performance</summary>

Compare staffing intensity across states.

![State Performance dashboard](docs/dashboard/02_state_performance.png)

</details>

<details>
<summary>3. Facility Performance</summary>

Filter facilities and compare their staffing metrics.

![Facility Performance dashboard](docs/dashboard/03_facility_performance.png)

</details>

<details>
<summary>4. Staffing Trends</summary>

Examine changes in nursing hours over the quarter.

![Staffing Trends dashboard](docs/dashboard/04_staffing_trends.png)

</details>

<details>
<summary>5. Workforce Composition</summary>

Compare employee and contract hours.

![Workforce Composition dashboard](docs/dashboard/05_workforce_composition.png)

</details>

<details>
<summary>6. Capacity and Occupancy</summary>

Review facility capacity and estimated occupancy.

![Capacity and Occupancy dashboard](docs/dashboard/06_capacity_and_occupancy.png)

</details>

<details>
<summary>7. Data Quality</summary>

Inspect warehouse checks and KPI reconciliation results.

![Data Quality dashboard](docs/dashboard/07_data_quality.png)

</details>

## Interpretation & Limitations

The reported weekend staffing reduction of 16.65% gives workforce planners a starting point for reviewing schedules against resident demand. Facility-level comparisons can help determine whether the pattern is widespread or concentrated in specific locations.

The data covers one quarter. It cannot establish long-term seasonality, current staffing conditions, or causal effects on clinical outcomes. Aggregate staffing figures alone cannot determine regulatory compliance or quality of care.

## Repository Guide

- [Redshift SQL](sql/redshift/) — warehouse and analytical SQL
- [Scripts](scripts/) — pipeline and supporting scripts
- [Dashboard data](dashboard_data/) — analytical snapshots
- [Documentation](docs/) — solution design, architecture, data dictionary, and quality assessment
- [GitHub Actions](.github/workflows/) — continuous integration workflows

## Run the Dashboard Locally

From the repository root, confirm that the processed CSV snapshots and validation reports are available. Then run these commands in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

These commands start the dashboard using existing data. Refreshing the source data and rebuilding the warehouse are separate operations.

## Security

Keep AWS credentials, Google Drive credentials, and sensitive configuration files out of version control. Review exported snapshots and screenshots before publishing them.

## Author

**Melkamu Teshome**

Data Engineer | Cloud Data Platforms | Analytics Engineering

[GitHub Profile](https://github.com/melkamuteshome)
