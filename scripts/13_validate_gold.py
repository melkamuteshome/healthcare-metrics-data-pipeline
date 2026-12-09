import boto3
import time
import math
import pandas as pd

client = boto3.client("redshift-data", region_name="us-east-1")

def query(sql):
    response = client.execute_statement(
        WorkgroupName="healthcare-metrics-wg",
        Database="healthcare_metrics_db",
        Sql=sql
    )

    while True:
        result = client.describe_statement(Id=response["Id"])
        status = result["Status"]

        if status == "FINISHED":
            break

        if status in ("FAILED", "ABORTED"):
            raise RuntimeError(result.get("Error", status))

        time.sleep(2)

    data = client.get_statement_result(Id=response["Id"])

    return [
        {
            col["name"]: next(iter(value.values()))
            for col, value in zip(data["ColumnMetadata"], row)
        }
        for row in data["Records"]
    ]

national = pd.read_csv(
    "data/processed/metrics/national_metrics.csv"
).iloc[0]

capacity = query("""
SELECT
    COUNT(eligible_beds) AS capacity_eligible_days,
    SUM(eligible_beds) AS eligible_bed_days,
    SUM(eligible_residents) AS eligible_resident_days,
    SUM(CASE
        WHEN eligible_beds IS NOT NULL
         AND resident_census > eligible_beds
        THEN 1 ELSE 0
    END) AS capacity_exceeded_days
FROM gold.staffing_base
""")[0]

weekend = query("""
SELECT is_weekend, hprd
FROM gold.weekend_metrics
""")

weekday_hprd = next(
    float(r["hprd"]) for r in weekend
    if not r["is_weekend"]
)

weekend_hprd = next(
    float(r["hprd"]) for r in weekend
    if r["is_weekend"]
)

gap = weekday_hprd - weekend_hprd
gap_pct = 100 * gap / weekday_hprd

checks = [
    (name, float(national[name]), float(value))
    for name, value in capacity.items()
]

checks.extend([
    ("weekday_hprd", 3.8994585189072435, weekday_hprd),
    ("weekend_hprd", 3.2500152883188056, weekend_hprd),
    ("weekend_gap", 0.6494432305884379, gap),
    ("weekend_gap_pct", 16.654702888606014, gap_pct)
])

report = []

print("\n=== FINAL GOLD VALIDATION ===\n")

for name, expected, actual in checks:
    passed = math.isclose(
        expected, actual,
        rel_tol=1e-9, abs_tol=1e-6
    )

    status = "PASS" if passed else "FAIL"

    print(f"{name:28} {actual:18.6f} {status}")

    report.append({
        "metric": name,
        "expected": expected,
        "actual": actual,
        "status": status
    })

df = pd.DataFrame(report)

df.to_csv(
    "data/processed/metrics/gold_final_validation.csv",
    index=False
)

passed = (df["status"] == "PASS").sum()

print(f"\nChecks passed: {passed}/{len(df)}")

if passed != len(df):
    raise RuntimeError("Gold validation failed")

print("CAPACITY AND WEEKEND VALIDATION COMPLETED")
