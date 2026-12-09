from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq

source = Path("data/processed/cloud_schema")
output = Path("sql/redshift/01_create_tables.sql")

def redshift_type(t):
    if pa.types.is_int32(t):
        return "INTEGER"
    if pa.types.is_int64(t):
        return "BIGINT"
    if pa.types.is_float64(t):
        return "DOUBLE PRECISION"
    if pa.types.is_boolean(t):
        return "BOOLEAN"
    if pa.types.is_date32(t):
        return "DATE"
    if pa.types.is_string(t):
        return "VARCHAR(1024)"
    raise ValueError(f"Unsupported type: {t}")

statements = []

for table in ["dim_date", "dim_facility", "fact_daily_staffing"]:
    schema = pq.read_schema(source / f"{table}.parquet")

    columns = []

    for field in schema:
        dtype = redshift_type(field.type)
        nullable = "" if field.nullable else " NOT NULL"
        columns.append(
            f'    "{field.name.lower()}" {dtype}{nullable}'
        )

    for layer in ["staging", "silver"]:
        ddl = (
            f"CREATE TABLE IF NOT EXISTS {layer}.{table} (\n"
            + ",\n".join(columns)
            + "\n)\nDISTSTYLE AUTO;"
        )
        statements.append(ddl)

    print(f"{table}: {len(schema)} columns")

output.write_text("\n\n".join(statements), encoding="utf-8")
print(f"SQL generated: {output}")
print(f"Total CREATE TABLE statements: {len(statements)}")
