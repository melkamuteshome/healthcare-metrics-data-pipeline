DELETE FROM staging.dim_date;
DELETE FROM staging.dim_facility;
DELETE FROM staging.fact_daily_staffing;

COPY staging.dim_date
FROM 's3://healthcare-metrics-datalake-melkamu/silver/dim_date/'
IAM_ROLE default
FORMAT AS PARQUET;

COPY staging.dim_facility
FROM 's3://healthcare-metrics-datalake-melkamu/silver/dim_facility/'
IAM_ROLE default
FORMAT AS PARQUET;

COPY staging.fact_daily_staffing
FROM 's3://healthcare-metrics-datalake-melkamu/silver/fact_daily_staffing/'
IAM_ROLE default
FORMAT AS PARQUET;
