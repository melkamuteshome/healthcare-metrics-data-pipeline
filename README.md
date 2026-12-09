# Healthcare Staffing Analytics
## End-to-End Data Engineering Project

### Project Overview
This project analyzes nursing home staffing, workforce composition, facility capacity, and estimated occupancy using Q2 2024 healthcare staffing data.

### Technology Stack
- Google Drive — Source data storage
- AWS Lambda — Incremental data ingestion
- Amazon S3 — Data lake storage
- AWS Glue and PySpark — Data transformation
- Amazon Redshift — Analytical data warehouse
- Python and Pandas — Data analysis and validation
- SQL — Dimensional modeling and business metrics
- Streamlit and Plotly — Interactive dashboards
- Git and GitHub — Version control

### Data Architecture
Google Drive → AWS Lambda → Amazon S3 Bronze → AWS Glue → Silver Layer → Amazon Redshift → Gold Metrics

The Streamlit dashboard currently uses validated analytical CSV snapshots rather than a live Redshift connection.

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