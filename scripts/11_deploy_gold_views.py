import boto3
import time
from pathlib import Path

client = boto3.client("redshift-data", region_name="us-east-1")

config = {
    "WorkgroupName": "healthcare-metrics-wg",
    "Database": "healthcare_metrics_db"
}

files = [
    "sql/redshift/05_create_gold_base.sql",
    "sql/redshift/06_create_gold_views.sql"
]

statements = []

for file in files:
    sql = Path(file).read_text(encoding="utf-8-sig")
    statements.extend(
        s.strip() for s in sql.split(";") if s.strip()
    )

response = client.batch_execute_statement(
    **config, Sqls=statements
)

while True:
    result = client.describe_statement(Id=response["Id"])
    status = result["Status"]

    if status == "FINISHED":
        break

    if status in ("FAILED", "ABORTED"):
        raise RuntimeError(result.get("Error", status))

    time.sleep(2)

for statement in statements:
    print(statement.splitlines()[0], "- PASS")

print(f"\nGold views deployed: {len(statements)}")

response = client.execute_statement(
    **config,
    Sql="SELECT * FROM gold.national_kpis"
)

while True:
    result = client.describe_statement(Id=response["Id"])

    if result["Status"] == "FINISHED":
        break

    if result["Status"] in ("FAILED", "ABORTED"):
        raise RuntimeError(result.get("Error"))

    time.sleep(2)

data = client.get_statement_result(Id=response["Id"])

print("\n=== NATIONAL HEALTHCARE KPIs ===")

for column, value in zip(
    data["ColumnMetadata"], data["Records"][0]
):
    print(f"{column['name']:30}: {next(iter(value.values()))}")

print("\nGOLD LAYER DEPLOYMENT COMPLETED")
