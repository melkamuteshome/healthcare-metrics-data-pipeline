# Healthcare Metrics Data Engineering Project

## AWS End-to-End Architecture

```mermaid
flowchart TD

    A[Google Drive - Healthcare CSV Files]
    B[Amazon EventBridge]
    C[AWS Lambda - Incremental Ingestion]
    D[AWS Secrets Manager]
    E[S3 - Ingestion Manifest]
    F[S3 Bronze - Raw CSV]
    G[AWS Step Functions]
    H[AWS Glue - PySpark ETL]
    I[AWS Glue Data Catalog]
    J[S3 Silver - Parquet]
    K[Amazon Redshift Serverless]
    L[Gold - Analytical KPI Tables]
    M[Amazon QuickSight Dashboard]
    N[Amazon CloudWatch]
    O[AWS IAM]
    P[GitHub Actions CI/CD]

    A --> C
    B --> C
    D --> C
    C <--> E
    C --> F
    C -->|New or modified files| G
    G --> H
    F --> H
    H --> I
    H --> J
    G -->|After successful ETL| K
    J --> K
    K --> L
    L --> M

    C -.-> N
    G -.-> N
    H -.-> N

    O -.-> C
    O -.-> H
    O -.-> K

    P -.-> C
    P -.-> H
    P -.-> G
```

## Architecture Characteristics

- Serverless-first AWS architecture
- Incremental Google Drive ingestion
- Bronze, Silver and Gold data layers
- Automated data quality validation
- Dimensional data modeling
- Idempotent data processing
- Centralized logging and monitoring
- Secure credential management
- Automated CI/CD deployment
- Cost-conscious infrastructure

## AWS Region

us-east-1

## Data Warehouse Model

The warehouse uses a star schema:

- fact_daily_staffing
- dim_facility
- dim_date

## Analytical Outputs

- National healthcare metrics
- State-level staffing metrics
- Estimated facility occupancy
- Contract staffing utilization
- Weekend staffing gap
- Monthly staffing trends
- Ownership and provider-type comparisons
- Data quality indicators
