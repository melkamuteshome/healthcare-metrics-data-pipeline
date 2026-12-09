
from pathlib import Path
import pandas as pd
import numpy as np

# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT / "data" / "raw"
OUTPUT_DIR = ROOT / "data" / "processed" / "dimensional"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

STAFFING_FILE = (
    RAW_DIR / "PBJ_Daily_Nurse_Staffing_Q2_2024.csv"
)

PROVIDER_FILE = (
    RAW_DIR / "NH_ProviderInfo_Oct2024.csv"
)

EXPECTED_ROWS = 1325324
HPRD_OUTLIER_LIMIT = 5.8426

print("=" * 65)
print("HEALTHCARE DIMENSIONAL MODEL")
print("=" * 65)

# ==================================================
# 2. LOAD SOURCE DATA
# ==================================================

staffing = pd.read_csv(
    STAFFING_FILE,
    dtype={
        "PROVNUM": "string",
        "COUNTY_FIPS": "string",
        "WorkDate": "string"
    },
    encoding="latin1",
    low_memory=False
)

provider_columns = [
    "CMS Certification Number (CCN)",
    "Provider Name",
    "City/Town",
    "State",
    "ZIP Code",
    "Ownership Type",
    "Provider Type",
    "Number of Certified Beds",
    "Provider Resides in Hospital",
    "Overall Rating",
    "Staffing Rating",
    "Processing Date"
]

providers = pd.read_csv(
    PROVIDER_FILE,
    usecols=provider_columns,
    dtype={
        "CMS Certification Number (CCN)": "string",
        "ZIP Code": "string"
    },
    encoding="utf-8-sig"
)

print(f"Staffing records: {len(staffing):,}")
print(f"Provider records: {len(providers):,}")

# ==================================================
# 3. STANDARDIZE IDENTIFIERS AND DATES
# ==================================================

staffing["PROVNUM"] = (
    staffing["PROVNUM"].str.strip().str.upper()
)

providers["CMS Certification Number (CCN)"] = (
    providers["CMS Certification Number (CCN)"]
    .str.strip()
    .str.upper()
)

staffing["work_date"] = pd.to_datetime(
    staffing["WorkDate"],
    format="%Y%m%d",
    errors="coerce"
)

if staffing["work_date"].isna().any():
    raise ValueError("Invalid staffing dates detected.")

if staffing["PROVNUM"].isna().any():
    raise ValueError("Missing staffing provider IDs.")

if staffing.duplicated(
    ["PROVNUM", "work_date"]
).any():
    raise ValueError("Duplicate staffing keys detected.")

# ==================================================
# 4. BUILD FACILITY DIMENSION
# ==================================================

dim_facility = providers.rename(columns={
    "CMS Certification Number (CCN)": "provider_id",
    "Provider Name": "facility_name",
    "City/Town": "city",
    "State": "state",
    "ZIP Code": "zip_code",
    "Ownership Type": "ownership_type",
    "Provider Type": "provider_type",
    "Number of Certified Beds": "certified_beds",
    "Provider Resides in Hospital": "in_hospital",
    "Overall Rating": "overall_rating",
    "Staffing Rating": "staffing_rating",
    "Processing Date": "provider_processing_date"
}).copy()

if dim_facility["provider_id"].isna().any():
    raise ValueError("Missing facility identifiers.")

if dim_facility["provider_id"].duplicated().any():
    raise ValueError("Duplicate facility identifiers.")

dim_facility["provider_match_status"] = "MATCHED"

# Preserve facilities missing from provider information

unmatched = staffing.loc[
    ~staffing["PROVNUM"].isin(
        dim_facility["provider_id"]
    ),
    ["PROVNUM", "PROVNAME", "CITY", "STATE"]
].drop_duplicates(subset=["PROVNUM"])

unmatched = unmatched.rename(columns={
    "PROVNUM": "provider_id",
    "PROVNAME": "facility_name",
    "CITY": "city",
    "STATE": "state"
})

unmatched["provider_match_status"] = "UNMATCHED"

dim_facility = pd.concat(
    [dim_facility, unmatched],
    ignore_index=True
)

dim_facility = (
    dim_facility
    .sort_values("provider_id")
    .reset_index(drop=True)
)

dim_facility.insert(
    0,
    "facility_key",
    np.arange(1, len(dim_facility) + 1)
)

dim_facility["certified_beds"] = pd.to_numeric(
    dim_facility["certified_beds"],
    errors="coerce"
).astype("Int64")

print(f"Facility dimension: {len(dim_facility):,}")
print(f"Fallback facilities: {len(unmatched):,}")

# ==================================================
# 5. BUILD DATE DIMENSION
# ==================================================

dates = pd.date_range(
    start="2024-04-01",
    end="2024-06-30",
    freq="D"
)

dim_date = pd.DataFrame({"full_date": dates})

dim_date["date_key"] = (
    dim_date["full_date"]
    .dt.strftime("%Y%m%d")
    .astype(int)
)

dim_date["year"] = dim_date["full_date"].dt.year
dim_date["quarter"] = dim_date["full_date"].dt.quarter
dim_date["month"] = dim_date["full_date"].dt.month
dim_date["month_name"] = dim_date["full_date"].dt.month_name()
dim_date["day"] = dim_date["full_date"].dt.day
dim_date["day_of_week"] = dim_date["full_date"].dt.day_name()

dim_date["is_weekend"] = (
    dim_date["full_date"].dt.day_of_week >= 5
)

print(f"Date dimension: {len(dim_date):,}")

# ==================================================
# 6. DEFINE STAFFING MEASUREMENTS
# ==================================================

categories = [
    "Hrs_RNDON",
    "Hrs_RNadmin",
    "Hrs_RN",
    "Hrs_LPNadmin",
    "Hrs_LPN",
    "Hrs_CNA",
    "Hrs_NAtrn",
    "Hrs_MedAide"
]

employee_columns = [
    f"{col}_emp" for col in categories
]

contract_columns = [
    f"{col}_ctr" for col in categories
]

hour_columns = (
    categories + employee_columns + contract_columns
)

for col in hour_columns + ["MDScensus"]:
    staffing[col] = pd.to_numeric(
        staffing[col],
        errors="raise"
    )

# ==================================================
# 7. BUILD DAILY STAFFING FACT TABLE
# ==================================================

fact = staffing[
    ["PROVNUM", "work_date", "MDScensus"]
    + hour_columns
].copy()

fact = fact.rename(columns={
    "PROVNUM": "provider_id",
    "MDScensus": "resident_census"
})

fact = fact.merge(
    dim_facility[
        [
            "provider_id",
            "facility_key",
            "provider_match_status"
        ]
    ],
    on="provider_id",
    how="left",
    validate="many_to_one"
)

fact["date_key"] = (
    fact["work_date"]
    .dt.strftime("%Y%m%d")
    .astype(int)
)

# ==================================================
# 8. CALCULATE PROVISIONAL BUSINESS METRICS
# ==================================================

fact["total_nursing_hours"] = (
    fact[categories].sum(axis=1, min_count=8)
)

fact["total_employee_hours"] = (
    fact[employee_columns].sum(axis=1, min_count=8)
)

fact["total_contract_hours"] = (
    fact[contract_columns].sum(axis=1, min_count=8)
)

fact["hprd"] = (
    fact["total_nursing_hours"]
    / fact["resident_census"].where(
        fact["resident_census"] > 0
    )
)

fact["contract_hours_pct"] = (
    100 * fact["total_contract_hours"]
    / fact["total_nursing_hours"].where(
        fact["total_nursing_hours"] > 0
    )
)

# ==================================================
# 9. APPLY DATA QUALITY FLAGS
# ==================================================

fact["flag_zero_census"] = (
    fact["resident_census"] == 0
)

fact["flag_zero_staffing"] = (
    (fact["total_nursing_hours"] == 0)
    & (fact["resident_census"] > 0)
)

fact["flag_high_hprd"] = (
    fact["hprd"] > HPRD_OUTLIER_LIMIT
)

fact["flag_unmatched_provider"] = (
    fact["provider_match_status"] == "UNMATCHED"
)

flag_columns = [
    "flag_zero_census",
    "flag_zero_staffing",
    "flag_high_hprd",
    "flag_unmatched_provider"
]

fact["flag_requires_review"] = (
    fact[flag_columns].any(axis=1)
)

# ==================================================
# 10. VALIDATE THE DIMENSIONAL MODEL
# ==================================================

checks = []

def validate(name, actual, expected):
    status = "PASS" if actual == expected else "FAIL"

    checks.append({
        "validation_rule": name,
        "actual": actual,
        "expected": expected,
        "status": status
    })

validate(
    "Source staffing row count",
    len(staffing),
    EXPECTED_ROWS
)

validate(
    "Fact row preservation",
    len(fact),
    len(staffing)
)

validate(
    "Facility dimension row count",
    len(dim_facility),
    14831
)

validate(
    "Date dimension row count",
    len(dim_date),
    91
)

validate(
    "Duplicate facility keys",
    int(dim_facility["facility_key"].duplicated().sum()),
    0
)

validate(
    "Duplicate date keys",
    int(dim_date["date_key"].duplicated().sum()),
    0
)

validate(
    "Duplicate fact composite keys",
    int(fact.duplicated(
        ["facility_key", "date_key"]
    ).sum()),
    0
)

validate(
    "Invalid facility foreign keys",
    int((~fact["facility_key"].isin(
        dim_facility["facility_key"]
    )).sum()),
    0
)

validate(
    "Invalid date foreign keys",
    int((~fact["date_key"].isin(
        dim_date["date_key"]
    )).sum()),
    0
)

validate(
    "Unmatched provider records preserved",
    int(fact["flag_unmatched_provider"].sum()),
    1547
)

validate(
    "Zero census records preserved",
    int(fact["flag_zero_census"].sum()),
    320
)

validate(
    "Zero staffing records preserved",
    int(fact["flag_zero_staffing"].sum()),
    2522
)

validate(
    "Undefined HPRD records",
    int(fact["hprd"].isna().sum()),
    320
)

validate(
    "Negative staffing measurements",
    int((fact[hour_columns] < 0).any(axis=1).sum()),
    0
)

validate(
    "Missing staffing measurements",
    int(fact[hour_columns].isna().any(axis=1).sum()),
    0
)

validation = pd.DataFrame(checks)

validation.to_csv(
    OUTPUT_DIR / "model_validation.csv",
    index=False
)

print("\nMODEL VALIDATION")
print(validation.to_string(index=False))

if (validation["status"] == "FAIL").any():
    raise RuntimeError(
        "Model validation failed. Review validation report."
    )

# ==================================================
# 11. EXPORT PARQUET TABLES
# ==================================================

tables = {
    "dim_facility": dim_facility,
    "dim_date": dim_date,
    "fact_daily_staffing": fact
}

for name, table in tables.items():

    output_file = OUTPUT_DIR / f"{name}.parquet"

    table.to_parquet(
        output_file,
        engine="pyarrow",
        compression="snappy",
        index=False
    )

    print(
        f"Saved {name}: "
        f"{len(table):,} rows | "
        f"{output_file.stat().st_size / 1024**2:.2f} MB"
    )

# ==================================================
# 12. FINAL SUMMARY
# ==================================================

print("\nDATA QUALITY FLAGS")

for col in flag_columns:
    print(f"{col}: {fact[col].sum():,}")

print("=" * 65)
print("SUCCESS: DIMENSIONAL MODEL CREATED")
print(f"Output directory: {OUTPUT_DIR}")
print("=" * 65)

