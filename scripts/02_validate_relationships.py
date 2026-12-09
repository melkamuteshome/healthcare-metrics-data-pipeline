
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

# Load only the columns needed for validation
staffing = pd.read_csv(
    RAW / "PBJ_Daily_Nurse_Staffing_Q2_2024.csv",
    usecols=["PROVNUM", "WorkDate"],
    dtype="string",
    encoding="cp1252"
)

providers = pd.read_csv(
    RAW / "NH_ProviderInfo_Oct2024.csv",
    usecols=["CMS Certification Number (CCN)"],
    dtype="string",
    encoding="cp1252"
)

providers = providers.rename(
    columns={"CMS Certification Number (CCN)": "PROVNUM"}
)

staffing["PROVNUM"] = staffing["PROVNUM"].str.strip()
providers["PROVNUM"] = providers["PROVNUM"].str.strip()

# Validate composite primary key
duplicate_keys = staffing.duplicated(
    subset=["PROVNUM", "WorkDate"]
).sum()

null_keys = (
    staffing[["PROVNUM", "WorkDate"]]
    .isna().any(axis=1).sum()
)

# Validate provider primary key
provider_duplicates = providers.duplicated(
    subset=["PROVNUM"]
).sum()

provider_nulls = providers["PROVNUM"].isna().sum()

# Validate reporting dates
dates = pd.to_datetime(
    staffing["WorkDate"],
    format="%Y%m%d",
    errors="coerce"
)

# Validate foreign key relationship
staffing_ids = set(staffing["PROVNUM"].dropna())
provider_ids = set(providers["PROVNUM"].dropna())

matched = staffing_ids & provider_ids
unmatched = staffing_ids - provider_ids

coverage = (
    len(matched) / len(staffing_ids) * 100
    if staffing_ids else 0
)

unmatched_rows = (~staffing["PROVNUM"].isin(provider_ids)).sum()

print("=" * 60)
print("DATASET RELATIONSHIP VALIDATION")
print("=" * 60)

print(f"Staffing records: {len(staffing):,}")
print(f"Unique staffing providers: {len(staffing_ids):,}")
print(f"Provider information records: {len(providers):,}")
print(f"Unique provider IDs: {len(provider_ids):,}")

print(f"\nDuplicate composite keys: {duplicate_keys:,}")
print(f"Null staffing keys: {null_keys:,}")
print(f"Duplicate provider keys: {provider_duplicates:,}")
print(f"Null provider keys: {provider_nulls:,}")

print(f"\nEarliest date: {dates.min()}")
print(f"Latest date: {dates.max()}")
print(f"Invalid dates: {dates.isna().sum():,}")

print(f"\nMatched providers: {len(matched):,}")
print(f"Unmatched providers: {len(unmatched):,}")
print(f"Unmatched staffing rows: {unmatched_rows:,}")
print(f"Provider matching rate: {coverage:.2f}%")

print("=" * 60)



# Export unmatched provider audit report
OUTPUT_DIR = ROOT / "data" / "processed" / "profiling"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

unmatched_report = (
    staffing.loc[~staffing["PROVNUM"].isin(provider_ids)]
    .groupby("PROVNUM", dropna=False)
    .agg(
        staffing_records=("WorkDate", "size"),
        first_date=("WorkDate", "min"),
        last_date=("WorkDate", "max")
    )
    .reset_index()
)

unmatched_report["match_status"] = "UNMATCHED"

unmatched_report.to_csv(
    OUTPUT_DIR / "unmatched_providers.csv",
    index=False
)

print("\nUNMATCHED PROVIDER AUDIT REPORT")
print(unmatched_report.to_string(index=False))

print(f"\nTotal unmatched providers: {len(unmatched_report)}")
print(f"Total affected rows: {unmatched_report['staffing_records'].sum()}")

print("\nAudit report saved successfully.")
