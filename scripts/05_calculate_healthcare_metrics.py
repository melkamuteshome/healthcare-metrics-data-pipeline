
from pathlib import Path

import numpy as np
import pandas as pd

# ==================================================
# 1. Project configuration
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_DIR = BASE_DIR / "data/processed/dimensional"
OUTPUT_DIR = BASE_DIR / "data/processed/metrics"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("HEALTHCARE KPI CALCULATION")
print("=" * 65)

# ==================================================
# 2. Load dimensional tables
# ==================================================

fact = pd.read_parquet(
    INPUT_DIR / "fact_daily_staffing.parquet"
)

facility = pd.read_parquet(
    INPUT_DIR / "dim_facility.parquet"
)

date = pd.read_parquet(
    INPUT_DIR / "dim_date.parquet"
)

source_rows = len(fact)

print(f"Fact records: {source_rows:,}")
print(f"Facilities: {len(facility):,}")
print(f"Dates: {len(date):,}")

# ==================================================
# 3. Join fact and dimension tables
# ==================================================

df = fact.merge(
    facility[
        [
            "facility_key",
            "facility_name",
            "state",
            "ownership_type",
            "provider_type",
            "certified_beds"
        ]
    ],
    on="facility_key",
    how="left",
    validate="many_to_one"
)

df = df.merge(
    date[
        [
            "date_key",
            "year",
            "month",
            "month_name",
            "is_weekend"
        ]
    ],
    on="date_key",
    how="left",
    validate="many_to_one"
)

assert len(df) == source_rows, "Join changed row count"

assert df["is_weekend"].notna().all(), \
    "Missing date dimension matches"

print(f"Joined records: {len(df):,}")

# ==================================================
# 4. Prepare analytical columns
# ==================================================

for col in [
    "state",
    "ownership_type",
    "provider_type"
]:
    df[col] = df[col].fillna("Unknown")

valid_census = df["resident_census"] > 0

df["hprd_eligible_hours"] = (
    df["total_nursing_hours"].where(valid_census, 0)
)

df["hprd_eligible_residents"] = (
    df["resident_census"].where(valid_census, 0)
)

df["certified_beds"] = pd.to_numeric(
    df["certified_beds"],
    errors="coerce"
)

valid_capacity = (
    df["certified_beds"].gt(0)
    & df["resident_census"].ge(0)
    & ~df["flag_unmatched_provider"]
)

df["eligible_bed_days"] = (
    df["certified_beds"].where(valid_capacity, 0)
)

df["eligible_resident_days"] = (
    df["resident_census"].where(valid_capacity, 0)
)

df["capacity_eligible"] = valid_capacity

df["capacity_exceeded"] = (
    valid_capacity
    & df["resident_census"].gt(df["certified_beds"])
)

# ==================================================
# 5. Safe division
# ==================================================

def safe_divide(numerator, denominator):

    return numerator.div(
        denominator.where(denominator > 0)
    )

# ==================================================
# 6. Reusable KPI aggregation function
# ==================================================

def calculate_metrics(data, group_columns):

    result = data.groupby(
        group_columns,
        dropna=False,
        observed=True
    ).agg(
        facility_count=("facility_key", "nunique"),
        facility_days=("facility_key", "size"),
        resident_days=("resident_census", "sum"),
        total_nursing_hours=("total_nursing_hours", "sum"),
        total_employee_hours=("total_employee_hours", "sum"),
        total_contract_hours=("total_contract_hours", "sum"),
        hprd_hours=("hprd_eligible_hours", "sum"),
        hprd_residents=("hprd_eligible_residents", "sum"),
        eligible_bed_days=("eligible_bed_days", "sum"),
        eligible_resident_days=("eligible_resident_days", "sum"),
        capacity_eligible_days=("capacity_eligible", "sum"),
        capacity_exceeded_days=("capacity_exceeded", "sum"),
        zero_census_records=("flag_zero_census", "sum"),
        zero_staffing_records=("flag_zero_staffing", "sum"),
        high_hprd_records=("flag_high_hprd", "sum"),
        unmatched_provider_records=("flag_unmatched_provider", "sum")
    ).reset_index()

    result["hprd"] = safe_divide(
        result["hprd_hours"],
        result["hprd_residents"]
    )

    result["contract_hours_pct"] = 100 * safe_divide(
        result["total_contract_hours"],
        result["total_nursing_hours"]
    )

    result["estimated_occupancy_pct"] = 100 * safe_divide(
        result["eligible_resident_days"],
        result["eligible_bed_days"]
    )

    result["capacity_coverage_pct"] = 100 * safe_divide(
        result["capacity_eligible_days"],
        result["facility_days"]
    )

    return result

# ==================================================
# 7. Generate analytical reports
# ==================================================

df["scope"] = "National"

df["day_type"] = np.where(
    df["is_weekend"],
    "Weekend",
    "Weekday"
)

report_config = {
    "national_metrics": ["scope"],
    "state_metrics": ["state"],
    "facility_metrics": [
        "facility_key",
        "provider_id",
        "facility_name",
        "state"
    ],
    "ownership_metrics": ["ownership_type"],
    "provider_type_metrics": ["provider_type"],
    "monthly_metrics": ["year", "month", "month_name"],
    "weekend_metrics": ["day_type"]
}

reports = {}

for report_name, group_columns in report_config.items():

    report = calculate_metrics(df, group_columns)

    reports[report_name] = report

    report.to_csv(
        OUTPUT_DIR / f"{report_name}.csv",
        index=False
    )

    print(f"Saved {report_name}: {len(report):,} rows")

# ==================================================
# 8. Weekend staffing gap
# ==================================================

weekend = reports["weekend_metrics"].set_index(
    "day_type"
)

weekday_hprd = weekend.loc["Weekday", "hprd"]
weekend_hprd = weekend.loc["Weekend", "hprd"]

weekend_gap = weekday_hprd - weekend_hprd

gap_pct = (
    weekend_gap / weekday_hprd * 100
    if weekday_hprd > 0
    else np.nan
)

weekend_gap_report = pd.DataFrame([{
    "weekday_hprd": weekday_hprd,
    "weekend_hprd": weekend_hprd,
    "weekend_staffing_gap": weekend_gap,
    "weekend_staffing_gap_pct": gap_pct
}])

weekend_gap_report.to_csv(
    OUTPUT_DIR / "weekend_staffing_gap.csv",
    index=False
)

# ==================================================
# 9. KPI validation
# ==================================================

checks = []

def record_check(rule, condition):

    checks.append({
        "validation_rule": rule,
        "status": "PASS" if condition else "FAIL"
    })

national = reports["national_metrics"].iloc[0]

record_check(
    "Fact row preservation",
    len(df) == source_rows
)

record_check(
    "National facility-day reconciliation",
    national["facility_days"] == source_rows
)

record_check(
    "National nursing hours reconciliation",
    np.isclose(
        national["total_nursing_hours"],
        fact["total_nursing_hours"].sum()
    )
)

record_check(
    "National resident days reconciliation",
    national["resident_days"] ==
    fact["resident_census"].sum()
)

record_check(
    "National HPRD formula",
    np.isclose(
        national["hprd"],
        df["hprd_eligible_hours"].sum()
        / df["hprd_eligible_residents"].sum()
    )
)

for name, report in reports.items():

    record_check(
        f"{name}: facility-day reconciliation",
        report["facility_days"].sum() == source_rows
    )

    record_check(
        f"{name}: nursing hours reconciliation",
        np.isclose(
            report["total_nursing_hours"].sum(),
            national["total_nursing_hours"]
        )
    )

    percentages = report["contract_hours_pct"].dropna()

    record_check(
        f"{name}: contract percentage range",
        percentages.between(0, 100.01).all()
    )

validation = pd.DataFrame(checks)

validation.to_csv(
    OUTPUT_DIR / "kpi_validation.csv",
    index=False
)

# ==================================================
# 10. Display final results
# ==================================================

print("\nNATIONAL HEALTHCARE METRICS")
print("=" * 65)

print(
    f"Total nursing hours: "
    f"{national['total_nursing_hours']:,.2f}"
)

print(
    f"Total resident days: "
    f"{national['resident_days']:,.0f}"
)

print(f"HPRD: {national['hprd']:.4f}")

print(
    f"Contract staffing: "
    f"{national['contract_hours_pct']:.2f}%"
)

print(
    f"Estimated occupancy: "
    f"{national['estimated_occupancy_pct']:.2f}%"
)

print(
    f"Capacity coverage: "
    f"{national['capacity_coverage_pct']:.2f}%"
)

print(f"Weekday HPRD: {weekday_hprd:.4f}")
print(f"Weekend HPRD: {weekend_hprd:.4f}")
print(f"Weekend staffing gap: {weekend_gap:.4f}")
print(f"Weekend staffing gap (%): {gap_pct:.2f}%")

print("\nKPI VALIDATION")
print(validation.to_string(index=False))

passed = validation["status"].eq("PASS").sum()

print(f"\nValidation passed: {passed}/{len(validation)}")

if passed != len(validation):
    raise RuntimeError("KPI validation failed")

print("=" * 65)
print("SUCCESS: HEALTHCARE METRICS CREATED")
print(f"Output directory: {OUTPUT_DIR}")
print("=" * 65)
