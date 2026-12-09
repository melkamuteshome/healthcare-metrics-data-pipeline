CREATE OR REPLACE VIEW gold.staffing_base AS
SELECT
    f.*,
    d.state,
    d.facility_name,
    d.ownership_type,
    d.provider_type,
    d.certified_beds,
    dt.year,
    dt.month,
    dt.month_name,
    dt.is_weekend,
    CASE
        WHEN d.certified_beds > 0
         AND f.resident_census >= 0
         AND NOT f.flag_unmatched_provider
        THEN d.certified_beds
    END AS eligible_beds,
    CASE
        WHEN d.certified_beds > 0
         AND f.resident_census >= 0
         AND NOT f.flag_unmatched_provider
        THEN f.resident_census
    END AS eligible_residents
FROM silver.fact_daily_staffing f
JOIN silver.dim_facility d
    ON f.facility_key = d.facility_key
JOIN silver.dim_date dt
    ON f.date_key = dt.date_key;

