# Healthcare Metrics Data Engineering Project

## Technology Selection and Justification

## 1. Design Principles

The technology stack is selected based on:

- Project requirements
- Scalability
- Cost efficiency
- Automation
- Data reliability
- Security
- Maintainability
- Reproducibility
- AWS-native integration

## 2. Technology Selection

### 2.1 Google Drive API

Purpose:
Automated source data discovery and retrieval.

Why selected:
- Required by the project.
- Supports programmatic file discovery.
- Provides file identifiers and modification timestamps.
- Supports incremental ingestion and pagination.

Alternative:
Manual CSV uploads.

Reason for rejection:
Manual uploads do not satisfy automated incremental
ingestion requirements.

### 2.2 AWS Lambda

Purpose:
Incremental data ingestion from Google Drive.

Why selected:
- Serverless execution.
- Python support.
- No continuously running infrastructure.
- Integration with S3 and Secrets Manager.
- Suitable for scheduled ingestion workloads.

Limitation:
Lambda execution time is limited to 15 minutes.
Large ingestion workloads must be divided into
bounded batches with retry support.

Alternative:
Amazon EC2.

Reason for rejection:
EC2 introduces additional infrastructure management
and potentially unnecessary running costs.

### 2.3 Amazon S3

Purpose:
Bronze and Silver data lake storage.

Why selected:
- Durable object storage.
- Scalable storage capacity.
- Cost-effective data retention.
- Supports CSV and Parquet formats.
- Integrates with Glue and Redshift.
- Supports versioning and lifecycle policies.

Alternative:
Relational database storage for raw files.

Reason for rejection:
Object storage is more appropriate for preserving
large raw source datasets.

### 2.4 AWS Glue

Purpose:
Data cleaning, validation and transformation.

Why selected:
- Managed serverless ETL.
- Native PySpark support.
- Distributed data processing.
- Integration with S3 and Redshift.
- Supports reusable transformation logic.
- Reduces infrastructure management.

Alternative:
Amazon EMR.

Reason for rejection:
The current workload does not justify additional
cluster configuration and management.

### 2.5 Apache Spark and PySpark

Purpose:
Distributed transformation of healthcare datasets.

Why selected:
- Scalable processing.
- Efficient joins and aggregations.
- Explicit schema management.
- Support for Spark SQL.
- Suitable for larger future datasets.

Alternative:
Pandas.

Reason for selection:
Pandas was appropriate for local prototyping.
PySpark provides a scalable production-oriented
implementation through AWS Glue.

### 2.6 Apache Parquet

Purpose:
Storage of validated Silver-layer datasets.

Why selected:
- Columnar storage.
- Efficient compression.
- Column pruning.
- Schema preservation.
- Reduced analytical scanning requirements.
- Compatible with Glue and Redshift.

Alternative:
CSV.

Reason for rejection:
CSV lacks native data types and columnar storage.

### 2.7 AWS Glue Data Catalog

Purpose:
Centralized metadata and schema management.

Why selected:
- Provides reusable table definitions.
- Supports schema discovery.
- Integrates with AWS analytical services.
- Improves dataset discoverability.

### 2.8 Amazon Redshift Serverless

Purpose:
Gold-layer analytical data warehouse.

Why selected:
- Managed analytical database.
- Supports SQL-based dimensional modeling.
- Supports complex joins and aggregations.
- Integrates with S3 and QuickSight.
- Avoids managing a provisioned cluster.
- Provides usage controls.

Alternative:
Amazon Athena.

Reason for selection:
Athena is suitable for querying S3 directly.
Redshift was selected to demonstrate a dedicated
analytical warehouse, dimensional tables and
warehouse loading strategies.

### 2.9 Amazon QuickSight

Purpose:
Interactive healthcare analytics dashboard.

Why selected:
- AWS-native business intelligence platform.
- Integration with Redshift.
- Interactive filters and visualizations.
- Managed dashboard infrastructure.
- Supports dashboard sharing.

Alternative:
Streamlit hosted on AWS.

Decision:
QuickSight is the proposed dashboard platform.
Streamlit remains an alternative if explicitly
required by the project.

### 2.10 Amazon EventBridge

Purpose:
Automated pipeline scheduling.

Why selected:
- Managed scheduling.
- Native AWS service integration.
- Eliminates manual pipeline initiation.
- Supports recurring ingestion execution.

### 2.11 AWS Step Functions

Purpose:
End-to-end workflow orchestration.

Why selected:
- Coordinates ingestion, ETL and warehouse loading.
- Supports conditional execution.
- Provides retry and error handling.
- Tracks workflow execution status.
- Avoids maintaining an orchestration server.

Alternative:
Apache Airflow on Amazon MWAA.

Reason for rejection:
The current workflow does not require the additional
operational complexity and recurring environment
costs of MWAA.

### 2.12 AWS Secrets Manager

Purpose:
Secure storage of Google Drive API credentials.

Why selected:
- Prevents hardcoded credentials.
- Supports controlled secret retrieval.
- Integrates with AWS IAM.
- Supports credential lifecycle management.

### 2.13 Amazon CloudWatch

Purpose:
Pipeline logging and operational monitoring.

Why selected:
- Centralized execution logs.
- Operational metrics.
- Error investigation.
- Failure alarms.
- Native AWS service integration.

### 2.14 AWS IAM

Purpose:
Authentication and authorization.

Why selected:
- Least-privilege access control.
- Service-specific execution roles.
- Controlled access to AWS resources.
- Supports temporary credentials.
- Supports GitHub OIDC authentication.

### 2.15 GitHub

Purpose:
Version control and final project submission.

Why selected:
- Centralized source code repository.
- Version history.
- Project documentation.
- Mermaid architecture diagram rendering.
- Reproducible implementation.
- Supports portfolio presentation and SME review.

### 2.16 GitHub Actions

Purpose:
Continuous integration and continuous deployment.

Why selected:
- Automated syntax validation.
- Automated testing.
- Configuration validation.
- Controlled AWS deployments.
- Integration with GitHub repositories.
- Supports OIDC-based AWS authentication.

### 2.17 Python

Purpose:
API ingestion, validation and automation.

Why selected:
- Extensive data engineering libraries.
- Google Drive API integration.
- AWS SDK integration through Boto3.
- PySpark compatibility.
- Reusable transformation and validation logic.

### 2.18 SQL

Purpose:
Data warehouse modeling and analytical reporting.

Why selected:
- Standard analytical query language.
- Supports dimensional modeling.
- Supports joins and aggregations.
- Enables reproducible KPI calculations.
- Supports dashboard-ready analytical views.

### 2.19 Pandas, NumPy, Matplotlib and Seaborn

Purpose:
Local exploratory analysis and prototype validation.

Why selected:
- Efficient local data profiling.
- Statistical analysis.
- Data quality investigation.
- KPI prototype development.
- Exploratory visualization.
- No additional AWS processing costs.

These libraries support local development and
validation rather than replacing the production
AWS pipeline.

## 3. Architecture Trade-offs

The selected architecture balances scalability,
operational simplicity, security and cost.

Trade-offs include:

- Lambda requires bounded execution workloads.
- Glue introduces distributed processing overhead.
- Redshift incurs compute and storage charges.
- QuickSight may incur subscription charges.
- Secrets Manager incurs secret storage charges.
- Step Functions adds orchestration complexity.

These costs and limitations will be managed through
appropriate configuration, monitoring and cleanup.

## 4. Cost Optimization Strategy

- Use serverless services where appropriate.
- Skip unchanged source files.
- Avoid unnecessary Glue job executions.
- Use compressed Parquet storage.
- Configure Redshift usage limits.
- Configure AWS billing alerts.
- Disable unused schedules.
- Remove unnecessary resources after project completion.
- Preserve source code and deployment configurations.

## 5. Conclusion

The selected technology stack supports an automated,
scalable and reproducible AWS data engineering
solution.

The architecture covers the complete data lifecycle:

Source ingestion
    -> Raw storage
    -> Data transformation
    -> Data quality validation
    -> Dimensional modeling
    -> Data warehouse
    -> Business intelligence

GitHub and GitHub Actions support version control,
automated testing, deployment and final submission.

Final technology decisions and implementation
limitations will be documented for SME review.
