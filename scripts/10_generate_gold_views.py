from pathlib import Path

metrics = """
    COUNT(DISTINCT provider_id) AS facility_count,
    COUNT(*) AS facility_days,
    SUM(resident_census) AS resident_days,
    SUM(total_nursing_hours) AS total_nursing_hours,
    SUM(total_employee_hours) AS total_employee_hours,
    SUM(total_contract_hours) AS total_contract_hours,

    SUM(CASE WHEN resident_census > 0
        THEN total_nursing_hours ELSE 0 END)
    / NULLIF(SUM(CASE WHEN resident_census > 0
        THEN resident_census ELSE 0 END), 0) AS hprd,

    100.0 * SUM(total_contract_hours)
    / NULLIF(SUM(total_nursing_hours), 0)
        AS contract_hours_pct,

    100.0 * SUM(eligible_residents)
    / NULLIF(SUM(eligible_beds), 0)
        AS estimated_occupancy_pct,

    100.0 * COUNT(eligible_beds)
    / NULLIF(COUNT(*), 0)
        AS capacity_coverage_pct,

    SUM(CASE WHEN flag_zero_census THEN 1 ELSE 0 END)
        AS zero_census_records,

    SUM(CASE WHEN flag_zero_staffing THEN 1 ELSE 0 END)
        AS zero_staffing_records,

    SUM(CASE WHEN flag_high_hprd THEN 1 ELSE 0 END)
        AS high_hprd_records,

    SUM(CASE WHEN flag_unmatched_provider THEN 1 ELSE 0 END)
        AS unmatched_provider_records
"""

views = {
    "national_kpis": [],
    "state_metrics": ["state"],
    "facility_metrics": [
        "provider_id", "facility_name", "state"
    ],
    "monthly_metrics": ["year", "month", "month_name"],
    "weekend_metrics": ["is_weekend"],
    "ownership_metrics": ["ownership_type"],
    "provider_type_metrics": ["provider_type"]
}

statements = []

for name, dimensions in views.items():
    prefix = ", ".join(dimensions) + ",\n" if dimensions else ""
    group = (
        "\nGROUP BY " + ", ".join(dimensions)
        if dimensions else ""
    )

    sql = (
        f"CREATE OR REPLACE VIEW gold.{name} AS\n"
        f"SELECT {prefix}{metrics}\n"
        f"FROM gold.staffing_base{group};"
    )

    statements.append(sql)

output = Path("sql/redshift/06_create_gold_views.sql")
output.write_text("\n\n".join(statements), encoding="utf-8")

print(f"Generated {len(statements)} analytical views")
print(f"SQL saved: {output}")
