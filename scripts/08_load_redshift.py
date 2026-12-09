import boto3
import time
from pathlib import Path

client = boto3.client("redshift-data", region_name="us-east-1")

config = {
    "WorkgroupName": "healthcare-metrics-wg",
    "Database": "healthcare_metrics_db"
}

def wait(statement_id):
    while True:
        result = client.describe_statement(Id=statement_id)
        status = result["Status"]

        if status == "FINISHED":
            return result

        if status in ("FAILED", "ABORTED"):
            raise RuntimeError(result.get("Error", status))

        time.sleep(2)

def execute(sql, fetch=False):
    response = client.execute_statement(
        **config, Sql=sql
    )
    wait(response["Id"])

    if fetch:
        return client.get_statement_result(
            Id=response["Id"]
        )["Records"]

def batch(statements):
    response = client.batch_execute_statement(
        **config, Sqls=statements
    )
    wait(response["Id"])

tables = {
    "dim_date": 91,
    "dim_facility": 14831,
    "fact_daily_staffing": 1325324
}

print("\n=== LOADING STAGING TABLES ===")

sql = Path(
    "sql/redshift/02_load_staging.sql"
).read_text(encoding="utf-8-sig")

statements = [
    s.strip() for s in sql.split(";") if s.strip()
]

batch(statements)
print("Staging load: SUCCESS")

print("\n=== VALIDATING STAGING DATA ===")

for table, expected in tables.items():
    rows = execute(
        f"SELECT COUNT(*) FROM staging.{table}",
        fetch=True
    )
    actual = rows[0][0]["longValue"]

    print(f"{table}: {actual:,} / {expected:,}")

    if actual != expected:
        raise ValueError(f"Row count mismatch: {table}")

print("\n=== PUBLISHING SILVER TABLES ===")

publish = []

for table in reversed(list(tables)):
    publish.append(f"DELETE FROM silver.{table}")

for table in tables:
    publish.append(
        f"INSERT INTO silver.{table} "
        f"SELECT * FROM staging.{table}"
    )

Path("sql/redshift/03_publish_silver.sql").write_text(
    ";\n\n".join(publish) + ";",
    encoding="utf-8"
)

batch(publish)

print("Silver publication: SUCCESS")

print("\n=== FINAL WAREHOUSE VALIDATION ===")

for table, expected in tables.items():
    rows = execute(
        f"SELECT COUNT(*) FROM silver.{table}",
        fetch=True
    )
    actual = rows[0][0]["longValue"]
    status = "PASS" if actual == expected else "FAIL"

    print(f"{table}: {actual:,} - {status}")

    if actual != expected:
        raise ValueError(f"Silver count mismatch: {table}")

print("\nREDSHIFT DATA LOADING COMPLETED")
