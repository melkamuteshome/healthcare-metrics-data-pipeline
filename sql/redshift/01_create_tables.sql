CREATE TABLE IF NOT EXISTS staging.dim_date (
    "full_date" DATE NOT NULL,
    "date_key" INTEGER,
    "year" INTEGER NOT NULL,
    "quarter" INTEGER NOT NULL,
    "month" INTEGER NOT NULL,
    "month_name" VARCHAR(1024) NOT NULL,
    "day" INTEGER NOT NULL,
    "day_of_week" VARCHAR(1024) NOT NULL,
    "is_weekend" BOOLEAN NOT NULL
)
DISTSTYLE AUTO;

CREATE TABLE IF NOT EXISTS silver.dim_date (
    "full_date" DATE NOT NULL,
    "date_key" INTEGER,
    "year" INTEGER NOT NULL,
    "quarter" INTEGER NOT NULL,
    "month" INTEGER NOT NULL,
    "month_name" VARCHAR(1024) NOT NULL,
    "day" INTEGER NOT NULL,
    "day_of_week" VARCHAR(1024) NOT NULL,
    "is_weekend" BOOLEAN NOT NULL
)
DISTSTYLE AUTO;

CREATE TABLE IF NOT EXISTS staging.dim_facility (
    "facility_key" BIGINT NOT NULL,
    "provider_id" VARCHAR(1024),
    "facility_name" VARCHAR(1024),
    "city" VARCHAR(1024),
    "state" VARCHAR(1024),
    "zip_code" VARCHAR(1024),
    "ownership_type" VARCHAR(1024),
    "certified_beds" BIGINT,
    "provider_type" VARCHAR(1024),
    "in_hospital" VARCHAR(1024),
    "overall_rating" BIGINT,
    "staffing_rating" BIGINT,
    "provider_processing_date" VARCHAR(1024),
    "provider_match_status" VARCHAR(1024) NOT NULL
)
DISTSTYLE AUTO;

CREATE TABLE IF NOT EXISTS silver.dim_facility (
    "facility_key" BIGINT NOT NULL,
    "provider_id" VARCHAR(1024),
    "facility_name" VARCHAR(1024),
    "city" VARCHAR(1024),
    "state" VARCHAR(1024),
    "zip_code" VARCHAR(1024),
    "ownership_type" VARCHAR(1024),
    "certified_beds" BIGINT,
    "provider_type" VARCHAR(1024),
    "in_hospital" VARCHAR(1024),
    "overall_rating" BIGINT,
    "staffing_rating" BIGINT,
    "provider_processing_date" VARCHAR(1024),
    "provider_match_status" VARCHAR(1024) NOT NULL
)
DISTSTYLE AUTO;

CREATE TABLE IF NOT EXISTS staging.fact_daily_staffing (
    "provider_id" VARCHAR(1024),
    "work_date" DATE,
    "resident_census" DOUBLE PRECISION,
    "hrs_rndon" DOUBLE PRECISION,
    "hrs_rnadmin" DOUBLE PRECISION,
    "hrs_rn" DOUBLE PRECISION,
    "hrs_lpnadmin" DOUBLE PRECISION,
    "hrs_lpn" DOUBLE PRECISION,
    "hrs_cna" DOUBLE PRECISION,
    "hrs_natrn" DOUBLE PRECISION,
    "hrs_medaide" DOUBLE PRECISION,
    "hrs_rndon_emp" DOUBLE PRECISION,
    "hrs_rnadmin_emp" DOUBLE PRECISION,
    "hrs_rn_emp" DOUBLE PRECISION,
    "hrs_lpnadmin_emp" DOUBLE PRECISION,
    "hrs_lpn_emp" DOUBLE PRECISION,
    "hrs_cna_emp" DOUBLE PRECISION,
    "hrs_natrn_emp" DOUBLE PRECISION,
    "hrs_medaide_emp" DOUBLE PRECISION,
    "hrs_rndon_ctr" DOUBLE PRECISION,
    "hrs_rnadmin_ctr" DOUBLE PRECISION,
    "hrs_rn_ctr" DOUBLE PRECISION,
    "hrs_lpnadmin_ctr" DOUBLE PRECISION,
    "hrs_lpn_ctr" DOUBLE PRECISION,
    "hrs_cna_ctr" DOUBLE PRECISION,
    "hrs_natrn_ctr" DOUBLE PRECISION,
    "hrs_medaide_ctr" DOUBLE PRECISION,
    "facility_key" BIGINT,
    "provider_match_status" VARCHAR(1024),
    "date_key" INTEGER,
    "total_nursing_hours" DOUBLE PRECISION,
    "total_employee_hours" DOUBLE PRECISION,
    "total_contract_hours" DOUBLE PRECISION,
    "hprd" DOUBLE PRECISION,
    "contract_hours_pct" DOUBLE PRECISION,
    "flag_zero_census" BOOLEAN NOT NULL,
    "flag_zero_staffing" BOOLEAN NOT NULL,
    "flag_high_hprd" BOOLEAN NOT NULL,
    "flag_unmatched_provider" BOOLEAN NOT NULL,
    "flag_requires_review" BOOLEAN NOT NULL
)
DISTSTYLE AUTO;

CREATE TABLE IF NOT EXISTS silver.fact_daily_staffing (
    "provider_id" VARCHAR(1024),
    "work_date" DATE,
    "resident_census" DOUBLE PRECISION,
    "hrs_rndon" DOUBLE PRECISION,
    "hrs_rnadmin" DOUBLE PRECISION,
    "hrs_rn" DOUBLE PRECISION,
    "hrs_lpnadmin" DOUBLE PRECISION,
    "hrs_lpn" DOUBLE PRECISION,
    "hrs_cna" DOUBLE PRECISION,
    "hrs_natrn" DOUBLE PRECISION,
    "hrs_medaide" DOUBLE PRECISION,
    "hrs_rndon_emp" DOUBLE PRECISION,
    "hrs_rnadmin_emp" DOUBLE PRECISION,
    "hrs_rn_emp" DOUBLE PRECISION,
    "hrs_lpnadmin_emp" DOUBLE PRECISION,
    "hrs_lpn_emp" DOUBLE PRECISION,
    "hrs_cna_emp" DOUBLE PRECISION,
    "hrs_natrn_emp" DOUBLE PRECISION,
    "hrs_medaide_emp" DOUBLE PRECISION,
    "hrs_rndon_ctr" DOUBLE PRECISION,
    "hrs_rnadmin_ctr" DOUBLE PRECISION,
    "hrs_rn_ctr" DOUBLE PRECISION,
    "hrs_lpnadmin_ctr" DOUBLE PRECISION,
    "hrs_lpn_ctr" DOUBLE PRECISION,
    "hrs_cna_ctr" DOUBLE PRECISION,
    "hrs_natrn_ctr" DOUBLE PRECISION,
    "hrs_medaide_ctr" DOUBLE PRECISION,
    "facility_key" BIGINT,
    "provider_match_status" VARCHAR(1024),
    "date_key" INTEGER,
    "total_nursing_hours" DOUBLE PRECISION,
    "total_employee_hours" DOUBLE PRECISION,
    "total_contract_hours" DOUBLE PRECISION,
    "hprd" DOUBLE PRECISION,
    "contract_hours_pct" DOUBLE PRECISION,
    "flag_zero_census" BOOLEAN NOT NULL,
    "flag_zero_staffing" BOOLEAN NOT NULL,
    "flag_high_hprd" BOOLEAN NOT NULL,
    "flag_unmatched_provider" BOOLEAN NOT NULL,
    "flag_requires_review" BOOLEAN NOT NULL
)
DISTSTYLE AUTO;