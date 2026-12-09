
from pathlib import Path

import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUTPUT_DIR = ROOT / "data" / "processed" / "profiling"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Staffing categories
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

hour_columns = [
    col
    for category in categories
    for col in [
        category,
        f"{category}_emp",
        f"{category}_ctr"
    ]
]

# Load only the required columns
staffing = pd.read_csv(
    RAW_DIR / "PBJ_Daily_Nurse_Staffing_Q2_2024.csv",
    usecols=["PROVNUM", "WorkDate", "MDScensus"] + hour_columns,
    dtype={"PROVNUM": str, "WorkDate": str},
    encoding="latin1",
    low_memory=False
)

reports = []

def record_check(rule, mask, severity):
    count = int(mask.sum())

    reports.append({
        "validation_rule": rule,
        "affected_rows": count,
        "affected_pct": round(
            count / len(staffing) * 100, 4
        ),
        "severity": severity,
        "status": "PASS" if count == 0 else "REVIEW"
    })

# 1. Convert measurements to numeric
for col in ["MDScensus"] + hour_columns:
    staffing[col] = pd.to_numeric(
        staffing[col], errors="coerce"
    )

record_check(
    "Missing or non-numeric measurements",
    staffing[["MDScensus"] + hour_columns]
    .isna().any(axis=1),
    "HIGH"
)

# 2. Validate resident census
record_check(
    "Negative resident census",
    staffing["MDScensus"] < 0,
    "HIGH"
)

record_check(
    "Zero resident census",
    staffing["MDScensus"] == 0,
    "REVIEW"
)

# 3. Validate staffing hours
record_check(
    "Negative staffing hours",
    (staffing[hour_columns] < 0).any(axis=1),
    "HIGH"
)

# 4. Reconcile total, employee and contractor hours
for category in categories:

    expected = (
        staffing[f"{category}_emp"]
        + staffing[f"{category}_ctr"]
    )

    difference = (
        staffing[category] - expected
    ).abs()

    record_check(
        f"{category}: hours reconciliation",
        difference > 0.02,
        "HIGH"
    )

# 5. Calculate total reported nursing hours
staffing["total_nursing_hours"] = staffing[
    categories
].sum(axis=1, min_count=len(categories))

record_check(
    "Zero nursing hours with positive census",
    (staffing["total_nursing_hours"] == 0)
    & (staffing["MDScensus"] > 0),
    "REVIEW"
)

# 6. Calculate hours per resident day
staffing["hprd"] = (
    staffing["total_nursing_hours"]
    / staffing["MDScensus"].where(
        staffing["MDScensus"] > 0
    )
)

valid_hprd = staffing.loc[
    (staffing["MDScensus"] > 0)
    & (staffing[categories] >= 0).all(axis=1),
    "hprd"
].dropna()

# 7. Statistical outlier detection
q1 = valid_hprd.quantile(0.25)
q3 = valid_hprd.quantile(0.75)

iqr = q3 - q1
upper_limit = q3 + 1.5 * iqr

record_check(
    "High HPRD statistical outliers",
    staffing["hprd"] > upper_limit,
    "REVIEW"
)

# 8. Export validation report
report_df = pd.DataFrame(reports)

report_df.to_csv(
    OUTPUT_DIR / "business_quality_report.csv",
    index=False
)

# 9. Export HPRD statistics
hprd_summary = valid_hprd.describe(
    percentiles=[0.25, 0.5, 0.75, 0.95, 0.99]
)

hprd_summary.to_csv(
    OUTPUT_DIR / "hprd_statistics.csv",
    header=["value"]
)

# 10. Export high HPRD records
staffing.loc[
    staffing["hprd"] > upper_limit,
    [
        "PROVNUM",
        "WorkDate",
        "MDScensus",
        "total_nursing_hours",
        "hprd"
    ]
].to_csv(
    OUTPUT_DIR / "hprd_outliers.csv",
    index=False
)

# 11. Assess bed capacity availability
provider = pd.read_csv(
    RAW_DIR / "NH_ProviderInfo_Oct2024.csv",
    dtype=str,
    encoding="latin1",
    low_memory=False
)

bed_columns = [
    col for col in provider.columns
    if "certified beds" in col.lower()
]

capacity_report = []

for col in bed_columns:
    beds = pd.to_numeric(
        provider[col], errors="coerce"
    )

    capacity_report.append({
        "column": col,
        "provider_records": len(provider),
        "missing_or_non_numeric": int(beds.isna().sum()),
        "zero_capacity": int((beds == 0).sum()),
        "negative_capacity": int((beds < 0).sum())
    })

if not capacity_report:
    capacity_report.append({
        "column": "Certified beds column not found"
    })

pd.DataFrame(capacity_report).to_csv(
    OUTPUT_DIR / "bed_capacity_report.csv",
    index=False
)

# Display results
print("=" * 70)
print("HEALTHCARE BUSINESS DATA QUALITY VALIDATION")
print("=" * 70)

print(f"\nTotal staffing records: {len(staffing):,}")

print("\nBUSINESS QUALITY REPORT")
print(report_df.to_string(index=False))

print("\nHPRD STATISTICS")
print(hprd_summary.to_string())

print(f"\nHPRD upper outlier limit: {upper_limit:.4f}")

print("\nBED CAPACITY REPORT")
print(pd.DataFrame(capacity_report).to_string(index=False))

print("\nReports saved successfully.")
print(f"Output directory: {OUTPUT_DIR}")
