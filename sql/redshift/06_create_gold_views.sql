CREATE OR REPLACE VIEW gold.national_kpis AS
SELECT 
    COUNT(DISTINCT provider_id) AS facility_count,
    COUNT(*) AS facility_days,
    SUM(resident_census) AS resident_days,
    SUM(total_nursing_hours) AS total_nursing_hours,
    SUM(total_employee_hours) AS total_employee_hours,
    SUM(total_contract_hours) AS total_contract_hours,

    SUM(CASE WHEN resident_census > 0
        THEN total_nursing_hours ELSE 0 END)
    / NULLIF(SUM(CASE WHEN resident_census > 0
        THEN resident_census ELSE 0 END), 0) AS hprd,

    100.0 * SUM(total_contract_hours)
    / NULLIF(SUM(total_nursing_hours), 0)
        AS contract_hours_pct,

    100.0 * SUM(eligible_residents)
    / NULLIF(SUM(eligible_beds), 0)
        AS estimated_occupancy_pct,

    100.0 * COUNT(eligible_beds)
    / NULLIF(COUNT(*), 0)
        AS capacity_coverage_pct,

    SUM(CASE WHEN flag_zero_census THEN 1 ELSE 0 END)
        AS zero_census_records,

    SUM(CASE WHEN flag_zero_staffing THEN 1 ELSE 0 END)
        AS zero_staffing_records,

    SUM(CASE WHEN flag_high_hprd THEN 1 ELSE 0 END)
        AS high_hprd_records,

    SUM(CASE WHEN flag_unmatched_provider THEN 1 ELSE 0 END)
        AS unmatched_provider_records

FROM gold.staffing_base;

CREATE OR REPLACE VIEW gold.state_metrics AS
SELECT state,

    COUNT(DISTINCT provider_id) AS facility_count,
    COUNT(*) AS facility_days,
    SUM(resident_census) AS resident_days,
    SUM(total_nursing_hours) AS total_nursing_hours,
    SUM(total_employee_hours) AS total_employee_hours,
    SUM(total_contract_hours) AS total_contract_hours,

    SUM(CASE WHEN resident_census > 0
        THEN total_nursing_hours ELSE 0 END)
    / NULLIF(SUM(CASE WHEN resident_census > 0
        THEN resident_census ELSE 0 END), 0) AS hprd,

    100.0 * SUM(total_contract_hours)
    / NULLIF(SUM(total_nursing_hours), 0)
        AS contract_hours_pct,

    100.0 * SUM(eligible_residents)
    / NULLIF(SUM(eligible_beds), 0)
        AS estimated_occupancy_pct,

    100.0 * COUNT(eligible_beds)
    / NULLIF(COUNT(*), 0)
        AS capacity_coverage_pct,

    SUM(CASE WHEN flag_zero_census THEN 1 ELSE 0 END)
        AS zero_census_records,

    SUM(CASE WHEN flag_zero_staffing THEN 1 ELSE 0 END)
        AS zero_staffing_records,

    SUM(CASE WHEN flag_high_hprd THEN 1 ELSE 0 END)
        AS high_hprd_records,

    SUM(CASE WHEN flag_unmatched_provider THEN 1 ELSE 0 END)
        AS unmatched_provider_records

FROM gold.staffing_base
GROUP BY state;

CREATE OR REPLACE VIEW gold.facility_metrics AS
SELECT provider_id, facility_name, state,

    COUNT(DISTINCT provider_id) AS facility_count,
    COUNT(*) AS facility_days,
    SUM(resident_census) AS resident_days,
    SUM(total_nursing_hours) AS total_nursing_hours,
    SUM(total_employee_hours) AS total_employee_hours,
    SUM(total_contract_hours) AS total_contract_hours,

    SUM(CASE WHEN resident_census > 0
        THEN total_nursing_hours ELSE 0 END)
    / NULLIF(SUM(CASE WHEN resident_census > 0
        THEN resident_census ELSE 0 END), 0) AS hprd,

    100.0 * SUM(total_contract_hours)
    / NULLIF(SUM(total_nursing_hours), 0)
        AS contract_hours_pct,

    100.0 * SUM(eligible_residents)
    / NULLIF(SUM(eligible_beds), 0)
        AS estimated_occupancy_pct,

    100.0 * COUNT(eligible_beds)
    / NULLIF(COUNT(*), 0)
        AS capacity_coverage_pct,

    SUM(CASE WHEN flag_zero_census THEN 1 ELSE 0 END)
        AS zero_census_records,

    SUM(CASE WHEN flag_zero_staffing THEN 1 ELSE 0 END)
        AS zero_staffing_records,

    SUM(CASE WHEN flag_high_hprd THEN 1 ELSE 0 END)
        AS high_hprd_records,

    SUM(CASE WHEN flag_unmatched_provider THEN 1 ELSE 0 END)
        AS unmatched_provider_records

FROM gold.staffing_base
GROUP BY provider_id, facility_name, state;

CREATE OR REPLACE VIEW gold.monthly_metrics AS
SELECT year, month, month_name,

    COUNT(DISTINCT provider_id) AS facility_count,
    COUNT(*) AS facility_days,
    SUM(resident_census) AS resident_days,
    SUM(total_nursing_hours) AS total_nursing_hours,
    SUM(total_employee_hours) AS total_employee_hours,
    SUM(total_contract_hours) AS total_contract_hours,

    SUM(CASE WHEN resident_census > 0
        THEN total_nursing_hours ELSE 0 END)
    / NULLIF(SUM(CASE WHEN resident_census > 0
        THEN resident_census ELSE 0 END), 0) AS hprd,

    100.0 * SUM(total_contract_hours)
    / NULLIF(SUM(total_nursing_hours), 0)
        AS contract_hours_pct,

    100.0 * SUM(eligible_residents)
    / NULLIF(SUM(eligible_beds), 0)
        AS estimated_occupancy_pct,

    100.0 * COUNT(eligible_beds)
    / NULLIF(COUNT(*), 0)
        AS capacity_coverage_pct,

    SUM(CASE WHEN flag_zero_census THEN 1 ELSE 0 END)
        AS zero_census_records,

    SUM(CASE WHEN flag_zero_staffing THEN 1 ELSE 0 END)
        AS zero_staffing_records,

    SUM(CASE WHEN flag_high_hprd THEN 1 ELSE 0 END)
        AS high_hprd_records,

    SUM(CASE WHEN flag_unmatched_provider THEN 1 ELSE 0 END)
        AS unmatched_provider_records

FROM gold.staffing_base
GROUP BY year, month, month_name;

CREATE OR REPLACE VIEW gold.weekend_metrics AS
SELECT is_weekend,

    COUNT(DISTINCT provider_id) AS facility_count,
    COUNT(*) AS facility_days,
    SUM(resident_census) AS resident_days,
    SUM(total_nursing_hours) AS total_nursing_hours,
    SUM(total_employee_hours) AS total_employee_hours,
    SUM(total_contract_hours) AS total_contract_hours,

    SUM(CASE WHEN resident_census > 0
        THEN total_nursing_hours ELSE 0 END)
    / NULLIF(SUM(CASE WHEN resident_census > 0
        THEN resident_census ELSE 0 END), 0) AS hprd,

    100.0 * SUM(total_contract_hours)
    / NULLIF(SUM(total_nursing_hours), 0)
        AS contract_hours_pct,

    100.0 * SUM(eligible_residents)
    / NULLIF(SUM(eligible_beds), 0)
        AS estimated_occupancy_pct,

    100.0 * COUNT(eligible_beds)
    / NULLIF(COUNT(*), 0)
        AS capacity_coverage_pct,

    SUM(CASE WHEN flag_zero_census THEN 1 ELSE 0 END)
        AS zero_census_records,

    SUM(CASE WHEN flag_zero_staffing THEN 1 ELSE 0 END)
        AS zero_staffing_records,

    SUM(CASE WHEN flag_high_hprd THEN 1 ELSE 0 END)
        AS high_hprd_records,

    SUM(CASE WHEN flag_unmatched_provider THEN 1 ELSE 0 END)
        AS unmatched_provider_records

FROM gold.staffing_base
GROUP BY is_weekend;

CREATE OR REPLACE VIEW gold.ownership_metrics AS
SELECT ownership_type,

    COUNT(DISTINCT provider_id) AS facility_count,
    COUNT(*) AS facility_days,
    SUM(resident_census) AS resident_days,
    SUM(total_nursing_hours) AS total_nursing_hours,
    SUM(total_employee_hours) AS total_employee_hours,
    SUM(total_contract_hours) AS total_contract_hours,

    SUM(CASE WHEN resident_census > 0
        THEN total_nursing_hours ELSE 0 END)
    / NULLIF(SUM(CASE WHEN resident_census > 0
        THEN resident_census ELSE 0 END), 0) AS hprd,

    100.0 * SUM(total_contract_hours)
    / NULLIF(SUM(total_nursing_hours), 0)
        AS contract_hours_pct,

    100.0 * SUM(eligible_residents)
    / NULLIF(SUM(eligible_beds), 0)
        AS estimated_occupancy_pct,

    100.0 * COUNT(eligible_beds)
    / NULLIF(COUNT(*), 0)
        AS capacity_coverage_pct,

    SUM(CASE WHEN flag_zero_census THEN 1 ELSE 0 END)
        AS zero_census_records,

    SUM(CASE WHEN flag_zero_staffing THEN 1 ELSE 0 END)
        AS zero_staffing_records,

    SUM(CASE WHEN flag_high_hprd THEN 1 ELSE 0 END)
        AS high_hprd_records,

    SUM(CASE WHEN flag_unmatched_provider THEN 1 ELSE 0 END)
        AS unmatched_provider_records

FROM gold.staffing_base
GROUP BY ownership_type;

CREATE OR REPLACE VIEW gold.provider_type_metrics AS
SELECT provider_type,

    COUNT(DISTINCT provider_id) AS facility_count,
    COUNT(*) AS facility_days,
    SUM(resident_census) AS resident_days,
    SUM(total_nursing_hours) AS total_nursing_hours,
    SUM(total_employee_hours) AS total_employee_hours,
    SUM(total_contract_hours) AS total_contract_hours,

    SUM(CASE WHEN resident_census > 0
        THEN total_nursing_hours ELSE 0 END)
    / NULLIF(SUM(CASE WHEN resident_census > 0
        THEN resident_census ELSE 0 END), 0) AS hprd,

    100.0 * SUM(total_contract_hours)
    / NULLIF(SUM(total_nursing_hours), 0)
        AS contract_hours_pct,

    100.0 * SUM(eligible_residents)
    / NULLIF(SUM(eligible_beds), 0)
        AS estimated_occupancy_pct,

    100.0 * COUNT(eligible_beds)
    / NULLIF(COUNT(*), 0)
        AS capacity_coverage_pct,

    SUM(CASE WHEN flag_zero_census THEN 1 ELSE 0 END)
        AS zero_census_records,

    SUM(CASE WHEN flag_zero_staffing THEN 1 ELSE 0 END)
        AS zero_staffing_records,

    SUM(CASE WHEN flag_high_hprd THEN 1 ELSE 0 END)
        AS high_hprd_records,

    SUM(CASE WHEN flag_unmatched_provider THEN 1 ELSE 0 END)
        AS unmatched_provider_records

FROM gold.staffing_base
GROUP BY provider_type;