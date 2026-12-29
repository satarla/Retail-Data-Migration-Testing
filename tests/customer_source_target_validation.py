
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

source = pd.read_csv(DATA_DIR / "customers.csv")
target = pd.read_csv(DATA_DIR / "target_customers.csv")

# Normalize column names
source.columns = source.columns.str.strip().str.lower()
target.columns = target.columns.str.strip().str.lower()

# Ignore Databricks technical column
target = target.drop(columns=["_rescued_data"], errors="ignore")

# Compare records using customer_id
comparison = source.merge(
    target,
    on="customer_id",
    how="outer",
    suffixes=("_source", "_target"),
    indicator=True
)

results = []

for _, row in comparison.iterrows():
    for column in ["customer_name", "city", "email", "created_date"]:
        source_value = row.get(f"{column}_source")
        target_value = row.get(f"{column}_target")

        if row["_merge"] != "both":
            status = "MISSING_OR_EXTRA"
        elif pd.isna(source_value) and pd.isna(target_value):
            status = "PASS"
        elif source_value == target_value:
            status = "PASS"
        else:
            status = "FAIL"

        results.append({
            "customer_id": row["customer_id"],
            "column_name": column,
            "source_value": source_value,
            "target_value": target_value,
            "status": status
        })

report = pd.DataFrame(results)

output_file = REPORT_DIR / "customer_source_target_validation.xlsx"
report.to_excel(output_file, index=False)

print(report)
print("\nValidation summary:")
print(report["status"].value_counts())
print(f"\nReport saved: {output_file}")

