import boto3
import time
import json
from pathlib import Path

client = boto3.client("redshift-data", region_name="us-east-1")

sql = Path(
    "sql/redshift/04_validate_warehouse.sql"
).read_text(encoding="utf-8-sig")

response = client.execute_statement(
    WorkgroupName="healthcare-metrics-wg",
    Database="healthcare_metrics_db",
    Sql=sql
)

statement_id = response["Id"]

while True:
    result = client.describe_statement(Id=statement_id)

    if result["Status"] == "FINISHED":
        break

    if result["Status"] in ("FAILED", "ABORTED"):
        raise RuntimeError(result.get("Error", result["Status"]))

    time.sleep(2)

records = client.get_statement_result(
    Id=statement_id
)["Records"]

report = []

print("\n=== WAREHOUSE DATA QUALITY VALIDATION ===\n")

for row in records:
    name = row[0]["stringValue"]
    violations = row[1]["longValue"]
    status = "PASS" if violations == 0 else "REVIEW"

    print(f"{name:40} {violations:>10,}  {status}")

    report.append({
        "validation": name,
        "violations": violations,
        "status": status
    })

passed = sum(r["status"] == "PASS" for r in report)

output = Path("data/processed/warehouse_validation.json")
output.write_text(json.dumps(report, indent=2))

print(f"\nChecks passed: {passed}/{len(report)}")
print(f"Report saved: {output}")
