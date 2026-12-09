# Healthcare Metrics Data Engineering Project

## 1. Executive Summary

This project implements an end-to-end AWS data engineering
pipeline to analyze nursing home staffing, resident census,
estimated occupancy, and workforce utilization across
United States healthcare facilities.

The solution automates data ingestion, transformation,
validation, dimensional modeling, analytical reporting,
and interactive dashboard delivery.

## 2. Business Objectives

- Analyze nursing staffing levels across facilities.
- Compare staffing performance across states.
- Evaluate estimated facility occupancy.
- Measure contract staffing utilization.
- Identify weekday and weekend staffing differences.
- Analyze relationships between staffing and occupancy.
- Support data-driven healthcare resource planning.

## 3. Data Sources

Primary dataset:

PBJ_Daily_Nurse_Staffing_Q2_2024.csv

Primary supporting dataset:

NH_ProviderInfo_Oct2024.csv

The local data inventory contains 21 CSV files, including
the primary staffing dataset and 20 supporting datasets.

Supporting datasets are profiled and retained for potential
analytical enrichment.

The original source is Google Drive.

## 4. Solution Architecture

Google Drive API
    -> AWS Lambda
    -> Amazon S3 Bronze
    -> AWS Glue PySpark
    -> Amazon S3 Silver
    -> Amazon Redshift Serverless Gold
    -> Amazon QuickSight

Supporting services:

- Amazon EventBridge
- AWS Step Functions
- AWS Glue Data Catalog
- AWS Secrets Manager
- Amazon CloudWatch
- AWS IAM
- GitHub Actions

AWS Region: us-east-1

## 5. Incremental Ingestion Strategy

AWS Lambda discovers source files through the Google
Drive API using paginated requests.

The ingestion process maintains a persistent manifest
containing:

- Google Drive file ID
- File name
- Modified timestamp
- File checksum, when available
- S3 object location
- Ingestion timestamp
- Processing status

New or modified files are downloaded and uploaded to
the S3 Bronze layer.

Unchanged files are skipped.

Large files are transferred using bounded-memory
streaming or multipart uploads.

The ingestion manifest is updated only after successful
file storage.

Downstream processing status is tracked separately to
allow failed transformations to be retried.

Repeated execution must not create duplicate analytical
records.

## 6. Data Lake Design

### Bronze Layer

Purpose: Preserve original source data.

Format: CSV

Characteristics:

- Original source files
- Source metadata
- Versioned ingestion history
- Auditable source records

### Silver Layer

Purpose: Store cleaned and validated data.

Format: Apache Parquet

Transformations:

- Schema validation
- Data type conversion
- Provider identifier standardization
- Date normalization
- Duplicate detection
- Missing value handling
- Business rule validation
- Facility enrichment
- Data quality flag creation

### Gold Layer

Purpose: Provide business-ready analytical data.

Platform: Amazon Redshift Serverless

Characteristics:

- Dimensional data model
- Aggregated healthcare metrics
- SQL analytical views
- Dashboard-ready datasets

## 7. Dimensional Data Model

The analytical warehouse follows a star schema.

### Fact Table

fact_daily_staffing

Grain: One record per provider per work date.

Measures:

- Resident census
- Total nursing hours
- Employee nursing hours
- Contract nursing hours
- Nursing hours per resident day
- Contract staffing percentage

Foreign keys:

- facility_key
- date_key

### Facility Dimension

dim_facility

Attributes:

- Provider ID
- Facility name
- City
- State
- ZIP code
- Ownership type
- Certified beds
- Provider type
- Overall rating
- Staffing rating
- Provider processing date
- Provider match status

### Date Dimension

dim_date

Attributes:

- Date key
- Full date
- Year
- Quarter
- Month
- Month name
- Day
- Day of week
- Weekend indicator

## 8. Healthcare KPI Definitions

### KPI 1: Nursing Hours per Resident Day

HPRD = Eligible nursing hours / Eligible resident days

Records with zero resident census are excluded from
the HPRD denominator and corresponding numerator.

Aggregate HPRD is calculated using sums rather than
averaging individual facility ratios.

### KPI 2: Contract Staffing Percentage

Contract Staffing Percentage =
Total contract nursing hours / Total nursing hours * 100

### KPI 3: Estimated Occupancy Percentage

Estimated Occupancy =
Eligible resident days / Eligible certified bed-days * 100

Only records meeting the capacity eligibility rules
are included.

The occupancy measure is an estimate because staffing
records are from Q2 2024 while provider capacity
information is from October 2024.

### KPI 4: Weekend Staffing Gap

Weekend Staffing Gap =
Weekday HPRD - Weekend HPRD

Weekend Staffing Gap Percentage =
(Weekday HPRD - Weekend HPRD) / Weekday HPRD * 100

### KPI 5: Total Nursing Hours

Total nursing hours are calculated from the selected
non-overlapping PBJ staffing categories.

Employee and contract components must not be added
again to the corresponding total staffing categories.

The project-specific staffing measure should not be
represented as an official CMS staffing rating.

## 9. Data Quality Framework

The pipeline implements the following controls:

- Source file readability
- Required column validation
- Primary key uniqueness
- Foreign key integrity
- Nonnegative staffing hours
- Nonnegative resident census
- Employee and contract hours reconciliation
- Valid reporting dates
- Zero census detection
- Zero staffing detection
- High HPRD detection
- Unmatched provider detection
- Capacity eligibility validation
- KPI reconciliation
- Percentage range validation

Critical validation failures prevent publication of
affected analytical outputs.

Noncritical anomalies are flagged and retained for
investigation.

## 10. Pipeline Orchestration

Amazon EventBridge initiates scheduled ingestion.

AWS Step Functions coordinates:

1. Incremental source ingestion
2. New-file detection
3. AWS Glue ETL execution
4. Data quality validation
5. Redshift staging and warehouse loading
6. Analytical metric generation
7. Final validation
8. Processing status update

Failed processing stages support retries.

Unchanged source files do not trigger unnecessary ETL
unless pending or failed processing requires recovery.

## 11. Data Warehouse Loading Strategy

Validated Parquet datasets are loaded into Redshift
staging tables.

Dimension tables are loaded before fact tables.

The warehouse uses transactional loading and
deterministic keys to prevent duplicate records.

Updated source records are merged or replaced at the
appropriate provider-date grain.

Analytical views and aggregations are refreshed only
after successful warehouse loading and validation.

## 12. Dashboard Design

The interactive dashboard will include:

- National KPI summary
- State-level staffing comparison
- Estimated occupancy analysis
- Staffing versus occupancy analysis
- Weekday versus weekend staffing
- Contract staffing utilization
- Monthly staffing trends
- Ownership type comparison
- Provider type comparison
- Data quality monitoring

Dashboard filters will support relevant combinations of:

- State
- Reporting period
- Ownership type
- Provider type
- Facility

## 13. Security

- Least-privilege IAM roles
- Private S3 buckets
- Encryption at rest
- Encryption in transit
- Secrets Manager for API credentials
- No hardcoded passwords or API keys
- GitHub OIDC authentication for AWS deployment
- Restricted warehouse and dashboard access

## 14. Monitoring and Error Handling

Amazon CloudWatch provides:

- Lambda execution logs
- Glue job execution logs
- Step Functions execution monitoring
- Pipeline failure alerts
- Operational metrics

Failed records and processing errors are recorded
for troubleshooting and controlled recovery.

## 15. CI/CD Strategy

GitHub stores:

- Python ingestion scripts
- PySpark ETL scripts
- SQL scripts
- Infrastructure configurations
- Automated tests
- Architecture documentation
- Project documentation

GitHub Actions performs:

- Python syntax validation
- Automated testing
- Configuration validation
- Controlled AWS deployment

Raw datasets, credentials, and virtual environments
must not be committed to GitHub.

## 16. Local Prototype Results

The local prototype successfully generated:

- Three dimensional Parquet tables
- Nine analytical and validation CSV files
- Ten healthcare visualizations
- 26 successful KPI validation checks

Preliminary analytical results:

- Nursing hours per resident day: 3.7141
- Contract staffing percentage: 7.0392%
- Estimated occupancy: 77.7718%
- Capacity coverage: 99.8833%
- Weekday HPRD: 3.8995
- Weekend HPRD: 3.2500
- Weekend staffing gap: 16.6547%
- Staffing and occupancy Pearson correlation: -0.0574

These results provide a baseline for validating
the subsequent AWS implementation.

## 17. Analytical Limitations

- Certified bed information is from a later reporting
  snapshot than the daily staffing dataset.
- Estimated occupancy is not an exact historical
  occupancy measurement.
- Aggregate staffing hours cannot establish individual
  employee overtime.
- Average length of stay cannot be reliably calculated
  without suitable admission and discharge data.
- Correlation does not establish causation.
- Data quality flags require investigation before
  drawing conclusions about individual facilities.

## 18. Cost Optimization

- Use serverless AWS services where appropriate.
- Process only new or modified source files.
- Use compressed Parquet storage.
- Configure appropriate Glue worker capacity.
- Configure Redshift usage limits.
- Avoid unnecessary continuously running infrastructure.
- Configure AWS Budgets and billing alerts.
- Disable schedules after project testing.
- Remove chargeable resources after final validation
  and submission evidence collection.

## 19. Acceptance Criteria

- Successful automated Google Drive ingestion
- Verified incremental processing
- Successful Bronze-to-Silver transformation
- Successful Silver-to-Gold warehouse loading
- Validated dimensional model
- Reconciled healthcare KPIs
- Working interactive dashboard
- Successful end-to-end execution
- Reproducible GitHub repository
- Complete project documentation
- Final presentation or demonstration

## 20. Project Review

The solution will be submitted through GitHub for
final SME review and approval.

The implementation proceeds before SME approval
according to the updated project execution plan.

## 21. Implementation Status

Local analytical prototype: Completed

AWS implementation: Pending

Production pipeline validation: Pending

Final submission: Pending

SME approval: Pending
