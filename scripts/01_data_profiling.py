from pathlib import Path
import hashlib
import gc
import re
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUTPUT_DIR = ROOT / "data" / "processed" / "profiling"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

inventory = []
column_profiles = []
quality_reports = []
join_keys = []
outliers = []


def file_checksum(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_csv_file(path):
    for encoding in ["utf-8-sig", "cp1252", "latin1"]:
        try:
            df = pd.read_csv(
                path,
                encoding=encoding,
                dtype=str,
                keep_default_na=False,
                on_bad_lines="error",
                low_memory=False
            )
            return df, encoding
        except UnicodeDecodeError:
            continue

    raise ValueError("Unable to decode file")


def is_candidate_key(column):
    name = re.sub(r"[^a-z0-9]", "", column.lower())

    return (
        name in [
            "provnum", "ccn", "providerid",
            "providernumber", "cmscertificationnumber",
            "state", "countyfips", "workdate",
            "cyqtr", "facilityid"
        ]
        or name.startswith("cmscertificationnumber")
        or name.endswith("id")
        or name.endswith("code")
    )


files = sorted(RAW_DIR.glob("*.csv"))

if not files:
    raise SystemExit("ERROR: No CSV files found in data/raw")

print("=" * 70)
print("HEALTHCARE DATA PROFILING")
print(f"CSV files discovered: {len(files)}")
print("=" * 70)

for index, path in enumerate(files, start=1):

    print(f"\n[{index}/{len(files)}] Processing: {path.name}")

    metadata = {
        "file_name": path.name,
        "size_mb": round(path.stat().st_size / (1024 ** 2), 2)
    }

    try:
        metadata["sha256"] = file_checksum(path)

        df, encoding = read_csv_file(path)

        rows, columns = df.shape

        # Treat empty and whitespace-only values as missing.
        for column in df.columns:
            df[column] = df[column].str.strip()
            df[column] = df[column].replace("", pd.NA)

        missing = df.isna().sum()
        total_missing = int(missing.sum())
        duplicates = int(df.duplicated().sum())

        inventory.append({
            **metadata,
            "rows": rows,
            "columns": columns,
            "encoding": encoding,
            "status": "READABLE" if rows else "NO_DATA_ROWS"
        })

        quality_reports.append({
            "file_name": path.name,
            "rows": rows,
            "columns": columns,
            "missing_cells": total_missing,
            "missing_percentage": round(
                total_missing / (rows * columns) * 100, 4
            ) if rows and columns else 0,
            "duplicate_rows": duplicates,
            "duplicate_percentage": round(
                duplicates / rows * 100, 4
            ) if rows else 0
        })

        for column in df.columns:

            series = df[column]
            non_null = series.dropna()
            unique_count = int(series.nunique())
            missing_count = int(missing[column])

            candidate_key = is_candidate_key(column)

            numeric = pd.to_numeric(
                non_null, errors="coerce"
            )

            numeric_ratio = (
                numeric.notna().mean()
                if len(non_null) else 0
            )

            inferred_type = (
                "numeric"
                if numeric_ratio == 1 and not candidate_key
                else "text_or_identifier"
            )

            column_profiles.append({
                "file_name": path.name,
                "column_name": column,
                "inferred_type": inferred_type,
                "missing_count": missing_count,
                "missing_percentage": round(
                    missing_count / rows * 100, 4
                ) if rows else 0,
                "unique_values": unique_count
            })

            if candidate_key:
                join_keys.append({
                    "file_name": path.name,
                    "column_name": column,
                    "unique_values": unique_count,
                    "missing_values": missing_count,
                    "is_unique_non_null": (
                        rows > 0
                        and unique_count == rows
                        and missing_count == 0
                    )
                })

            # IQR-based numerical outlier screening.
            if inferred_type == "numeric":

                values = numeric.replace(
                    [np.inf, -np.inf], np.nan
                ).dropna()

                if len(values) >= 4:
                    q1 = values.quantile(0.25)
                    q3 = values.quantile(0.75)
                    iqr = q3 - q1

                    lower = q1 - 1.5 * iqr
                    upper = q3 + 1.5 * iqr

                    count = int(
                        ((values < lower) |
                         (values > upper)).sum()
                    )

                    outliers.append({
                        "file_name": path.name,
                        "column_name": column,
                        "minimum": values.min(),
                        "maximum": values.max(),
                        "mean": values.mean(),
                        "median": values.median(),
                        "lower_bound": lower,
                        "upper_bound": upper,
                        "outlier_count": count,
                        "outlier_percentage": round(
                            count / len(values) * 100, 4
                        )
                    })

        print(f"  Rows: {rows:,}")
        print(f"  Columns: {columns}")
        print(f"  Missing cells: {total_missing:,}")
        print(f"  Duplicate rows: {duplicates:,}")
        print("  Status: READABLE")

        del df, series, non_null, numeric
        gc.collect()

    except Exception as error:

        inventory.append({
            **metadata,
            "status": "FAILED",
            "error": str(error)
        })

        print(f"  ERROR: {error}")


reports = {
    "dataset_inventory.csv": inventory,
    "column_profile.csv": column_profiles,
    "data_quality_report.csv": quality_reports,
    "potential_join_keys.csv": join_keys,
    "outlier_report.csv": outliers
}

for filename, records in reports.items():
    pd.DataFrame(records).to_csv(
        OUTPUT_DIR / filename, index=False
    )

# Visualize missing data by dataset.
quality_df = pd.DataFrame(quality_reports)

if not quality_df.empty:

    chart_data = quality_df.sort_values(
        "missing_percentage"
    )

    plt.figure(figsize=(14, 10))

    plt.barh(
        chart_data["file_name"],
        chart_data["missing_percentage"],
        color="steelblue"
    )

    plt.xlabel("Missing values (%)")
    plt.ylabel("Dataset")
    plt.title("Healthcare Dataset Missing Values")
    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "missing_values.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()


print("\n" + "=" * 70)
print("DATA PROFILING FINISHED")
print("=" * 70)

inventory_df = pd.DataFrame(inventory)

print(inventory_df[
    ["file_name", "size_mb", "status"]
].to_string(index=False))

print(f"\nFiles discovered: {len(files)}")
print(f"Files profiled: {len(quality_reports)}")
print(f"Reports saved to: {OUTPUT_DIR}")

if any(item["status"] != "READABLE" for item in inventory):
    raise SystemExit("WARNING: Review failed or empty datasets.")

print("SUCCESS: All discovered datasets are readable.")

