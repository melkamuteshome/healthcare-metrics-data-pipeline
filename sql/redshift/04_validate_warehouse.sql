SELECT 'Duplicate date keys' AS validation,
       COUNT(*) - COUNT(DISTINCT date_key) AS violations
FROM silver.dim_date

UNION ALL

SELECT 'Duplicate facility keys',
       COUNT(*) - COUNT(DISTINCT facility_key)
FROM silver.dim_facility

UNION ALL

SELECT 'Duplicate provider-date records', COUNT(*)
FROM (
    SELECT provider_id, work_date
    FROM silver.fact_daily_staffing
    GROUP BY provider_id, work_date
    HAVING COUNT(*) > 1
) d

UNION ALL

SELECT 'Missing date references', COUNT(*)
FROM silver.fact_daily_staffing f
LEFT JOIN silver.dim_date d
    ON f.date_key = d.date_key
WHERE d.date_key IS NULL

UNION ALL

SELECT 'Missing facility references', COUNT(*)
FROM silver.fact_daily_staffing f
LEFT JOIN silver.dim_facility d
    ON f.facility_key = d.facility_key
WHERE d.facility_key IS NULL

UNION ALL

SELECT 'Negative resident census', COUNT(*)
FROM silver.fact_daily_staffing
WHERE resident_census < 0

UNION ALL

SELECT 'Negative nursing hours', COUNT(*)
FROM silver.fact_daily_staffing
WHERE total_nursing_hours < 0

UNION ALL

SELECT 'Records outside Q2 2024', COUNT(*)
FROM silver.fact_daily_staffing
WHERE work_date < DATE '2024-04-01'
   OR work_date > DATE '2024-06-30'
   OR work_date IS NULL

UNION ALL

SELECT 'Missing provider identifiers', COUNT(*)
FROM silver.fact_daily_staffing
WHERE provider_id IS NULL
   OR TRIM(provider_id) = ''

UNION ALL

SELECT 'Staffing hours reconciliation', COUNT(*)
FROM silver.fact_daily_staffing
WHERE ABS(total_nursing_hours -
    (total_employee_hours + total_contract_hours)) > 0.1;
