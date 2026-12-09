DELETE FROM silver.fact_daily_staffing;

DELETE FROM silver.dim_facility;

DELETE FROM silver.dim_date;

INSERT INTO silver.dim_date SELECT * FROM staging.dim_date;

INSERT INTO silver.dim_facility SELECT * FROM staging.dim_facility;

INSERT INTO silver.fact_daily_staffing SELECT * FROM staging.fact_daily_staffing;