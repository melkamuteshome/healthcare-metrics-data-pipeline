
from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

# =====================================================
# 1. CONFIGURATION
# =====================================================

ROOT = Path(__file__).resolve().parents[1]

METRICS_DIR = ROOT / "data" / "processed" / "metrics"
OUTPUT_DIR = ROOT / "data" / "processed" / "visualizations"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

plt.rcParams.update({
    "figure.figsize": (12, 6),
    "figure.dpi": 120,
    "font.size": 11,
    "axes.titlesize": 16,
    "axes.labelsize": 12
})

# =====================================================
# 2. LOAD METRIC DATASETS
# =====================================================

national = pd.read_csv(METRICS_DIR / "national_metrics.csv")
state = pd.read_csv(METRICS_DIR / "state_metrics.csv")
facility = pd.read_csv(METRICS_DIR / "facility_metrics.csv")
monthly = pd.read_csv(METRICS_DIR / "monthly_metrics.csv")
ownership = pd.read_csv(METRICS_DIR / "ownership_metrics.csv")
provider = pd.read_csv(METRICS_DIR / "provider_type_metrics.csv")
weekend = pd.read_csv(METRICS_DIR / "weekend_metrics.csv")
gap = pd.read_csv(METRICS_DIR / "weekend_staffing_gap.csv")

print("SUCCESS: Metric datasets loaded")

generated = []


def save_chart(filename):
    plt.tight_layout()
    path = OUTPUT_DIR / filename
    plt.savefig(path, dpi=200, bbox_inches="tight")
    plt.close()
    generated.append(path)
    print(f"CREATED: {filename}")


def horizontal_chart(df, category, metric,
                     title, xlabel, filename,
                     top_n=None):

    plot_data = df[[category, metric]].dropna()
    plot_data = plot_data.sort_values(
        metric, ascending=False
    )

    if top_n is not None:
        plot_data = plot_data.head(top_n)

    plot_data = plot_data.sort_values(metric)

    plt.figure(figsize=(12, 7))

    plt.barh(
        plot_data[category].astype(str),
        plot_data[metric],
        color="#2878B5"
    )

    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel("")
    save_chart(filename)


# =====================================================
# 3. NATIONAL KPI SUMMARY
# =====================================================

n = national.iloc[0]
g = gap.iloc[0]

kpis = [
    ("Nursing hours per resident day",
     f"{n['hprd']:.2f}"),
    ("Contract staffing share",
     f"{n['contract_hours_pct']:.2f}%"),
    ("Estimated occupancy",
     f"{n['estimated_occupancy_pct']:.2f}%"),
    ("Weekend staffing gap",
     f"{g['weekend_staffing_gap_pct']:.2f}%"),
    ("Capacity data coverage",
     f"{n['capacity_coverage_pct']:.2f}%")
]

fig, ax = plt.subplots(figsize=(12, 7))
ax.axis("off")

ax.set_title(
    "National Nursing Facility KPI Summary - Q2 2024",
    fontweight="bold",
    pad=25
)

for i, (label, value) in enumerate(kpis):
    y = 0.85 - i * 0.17

    ax.text(
        0.05, y, label,
        fontsize=14,
        transform=ax.transAxes
    )

    ax.text(
        0.95, y, value,
        fontsize=20,
        fontweight="bold",
        color="#2878B5",
        ha="right",
        transform=ax.transAxes
    )

save_chart("01_national_kpi_summary.png")

# =====================================================
# 4. STATE STAFFING COMPARISON
# =====================================================

horizontal_chart(
    state,
    "state",
    "hprd",
    "Top 15 States/Territories by Nursing HPRD",
    "Hours per resident day",
    "02_state_staffing.png",
    top_n=15
)

# =====================================================
# 5. STATE OCCUPANCY COMPARISON
# =====================================================

horizontal_chart(
    state,
    "state",
    "estimated_occupancy_pct",
    "Top 15 States/Territories by Estimated Occupancy",
    "Estimated occupancy (%)",
    "03_state_occupancy.png",
    top_n=15
)

# =====================================================
# 6. STAFFING VS OCCUPANCY
# =====================================================

scatter_data = facility[
    ["estimated_occupancy_pct", "hprd"]
].dropna()

plt.figure(figsize=(12, 7))

sns.scatterplot(
    data=scatter_data,
    x="estimated_occupancy_pct",
    y="hprd",
    alpha=0.35,
    s=18
)

plt.title("Facility Staffing vs Estimated Occupancy")
plt.xlabel("Estimated occupancy (%)")
plt.ylabel("Nursing hours per resident day")

save_chart("04_staffing_vs_occupancy.png")

correlation = scatter_data[
    "estimated_occupancy_pct"
].corr(scatter_data["hprd"])

print(f"Pearson correlation: {correlation:.4f}")

# =====================================================
# 7. WEEKDAY VS WEEKEND STAFFING
# =====================================================

plt.figure(figsize=(9, 6))

bars = plt.bar(
    ["Weekday", "Weekend"],
    [g["weekday_hprd"], g["weekend_hprd"]],
    color=["#2878B5", "#E07A5F"]
)

plt.bar_label(bars, fmt="%.2f", padding=4)

plt.title("Weekday vs Weekend Nursing Staffing")
plt.ylabel("Hours per resident day")

plt.ylim(
    0,
    max(g["weekday_hprd"], g["weekend_hprd"]) * 1.2
)

save_chart("05_weekend_staffing.png")

# =====================================================
# 8. EMPLOYEE VS CONTRACT STAFFING
# =====================================================

plt.figure(figsize=(9, 7))

plt.pie(
    [
        n["total_employee_hours"],
        n["total_contract_hours"]
    ],
    labels=["Employee hours", "Contract hours"],
    autopct="%1.2f%%",
    startangle=90,
    colors=["#2878B5", "#E07A5F"],
    wedgeprops={"width": 0.45}
)

plt.title("National Nursing Staffing Composition")

save_chart("06_contract_staffing.png")

# =====================================================
# 9. MONTHLY STAFFING TRENDS
# =====================================================

month_candidates = [
    "year_month",
    "month",
    "month_name",
    "month_key",
    "month_start",
    "month_label",
    "month_number",
    "month_num",
    "report_month"
]

month_column = next(
    (col for col in month_candidates
     if col in monthly.columns),
    None
)

if month_column is None:
    raise ValueError(
        f"Monthly grouping column not found: "
        f"{monthly.columns.tolist()}"
    )

monthly_plot = monthly.copy()

if month_column == "month_name":
    month_order = {
        "April": 4, "May": 5, "June": 6,
        "Apr": 4, "Jun": 6
    }

    monthly_plot["_sort"] = (
        monthly_plot[month_column].map(month_order)
    )

    monthly_plot = monthly_plot.sort_values("_sort")
else:
    monthly_plot = monthly_plot.sort_values(month_column)

plt.figure(figsize=(10, 6))

plt.plot(
    monthly_plot[month_column].astype(str),
    monthly_plot["hprd"],
    marker="o",
    linewidth=2.5
)

plt.title("Monthly Nursing Staffing Trend - Q2 2024")
plt.xlabel("Month")
plt.ylabel("Hours per resident day")

save_chart("07_monthly_trends.png")

# =====================================================
# 10. OWNERSHIP TYPE COMPARISON
# =====================================================

horizontal_chart(
    ownership,
    "ownership_type",
    "hprd",
    "Nursing Staffing by Ownership Type",
    "Hours per resident day",
    "08_ownership_staffing.png"
)

# =====================================================
# 11. PROVIDER TYPE COMPARISON
# =====================================================

horizontal_chart(
    provider,
    "provider_type",
    "hprd",
    "Nursing Staffing by Provider Type",
    "Hours per resident day",
    "09_provider_type_staffing.png"
)

# =====================================================
# 12. DATA QUALITY EXCEPTIONS
# =====================================================

quality = pd.DataFrame({
    "exception": [
        "Zero census",
        "Zero staffing",
        "High HPRD",
        "Unmatched provider"
    ],
    "records": [
        n["zero_census_records"],
        n["zero_staffing_records"],
        n["high_hprd_records"],
        n["unmatched_provider_records"]
    ]
})

quality = quality.sort_values("records")

plt.figure(figsize=(11, 6))

bars = plt.barh(
    quality["exception"],
    quality["records"],
    color="#E07A5F"
)

plt.bar_label(
    bars,
    labels=[f"{x:,.0f}" for x in quality["records"]],
    padding=4
)

plt.xlim(0, quality["records"].max() * 1.2)
plt.title("Data Quality Exceptions - Q2 2024")
plt.xlabel("Flagged facility-day records")

save_chart("10_data_quality.png")

# =====================================================
# 13. FINAL VALIDATION
# =====================================================

valid_files = [
    path for path in generated
    if path.exists() and path.stat().st_size > 0
]

print("\n" + "=" * 65)
print(f"Visualizations validated: {len(valid_files)}/10")

if len(valid_files) != 10:
    raise RuntimeError("Visualization validation failed")

print("SUCCESS: HEALTHCARE VISUALIZATIONS CREATED")
print(f"Output directory: {OUTPUT_DIR}")
print("=" * 65)
