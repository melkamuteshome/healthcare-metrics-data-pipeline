import boto3
import pandas as pd
import math
import time
from pathlib import Path

client = boto3.client("redshift-data", region_name="us-east-1")

response = client.execute_statement(
    WorkgroupName="healthcare-metrics-wg",
    Database="healthcare_metrics_db",
    Sql="SELECT * FROM gold.national_kpis"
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

actual = {
    col["name"]: next(iter(value.values()))
    for col, value in zip(
        data["ColumnMetadata"],
        data["Records"][0]
    )
}

expected = pd.read_csv(
    "data/processed/metrics/national_metrics.csv"
).iloc[0]

metrics = [
    "facility_count",
    "facility_days",
    "resident_days",
    "total_nursing_hours",
    "total_employee_hours",
    "total_contract_hours",
    "hprd",
    "contract_hours_pct",
    "estimated_occupancy_pct",
    "capacity_coverage_pct",
    "zero_census_records",
    "zero_staffing_records",
    "high_hprd_records",
    "unmatched_provider_records"
]

report = []

print("\n=== PYTHON VS REDSHIFT KPI RECONCILIATION ===\n")

for metric in metrics:
    baseline = float(expected[metric])
    observed = float(actual[metric])

    passed = math.isclose(
        baseline,
        observed,
        rel_tol=1e-9,
        abs_tol=1e-6
    )

    status = "PASS" if passed else "FAIL"

    print(
        f"{metric:30} "
        f"{baseline:18.6f} "
        f"{observed:18.6f} "
        f"{status}"
    )

    report.append({
        "metric": metric,
        "python_baseline": baseline,
        "redshift_actual": observed,
        "absolute_difference": abs(baseline - observed),
        "status": status
    })

df = pd.DataFrame(report)

output = Path(
    "data/processed/metrics/redshift_kpi_reconciliation.csv"
)

df.to_csv(output, index=False)

passed = (df["status"] == "PASS").sum()

print(f"\nChecks passed: {passed}/{len(df)}")
print(f"Report saved: {output}")

if passed != len(df):
    raise RuntimeError("KPI reconciliation failed")

print("\nALL 14 NATIONAL KPI CHECKS PASSED")
