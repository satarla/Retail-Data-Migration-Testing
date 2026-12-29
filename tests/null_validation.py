
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

TABLES = [
    "customers",
    "products",
    "orders",
    "order_items"
]

results = []

for table in TABLES:
    print(f"\nValidating NULL values: {table}")

    for data_type, prefix in [
        ("Source", ""),
        ("Target", "target_")
    ]:
        file_path = DATA_DIR / f"{prefix}{table}.csv"
        df = pd.read_csv(file_path)

        df.columns = df.columns.str.strip().str.lower()

        for column in df.columns:
            if column == "_rescued_data":
                continue

            null_count = df[column].isna().sum()

            status = "PASS" if null_count == 0 else "FAIL"

            results.append({
                "table": table,
                "data_type": data_type,
                "column": column,
                "null_count": int(null_count),
                "status": status
            })

            print(f"{data_type} | {column}: {null_count} - {status}")

report = pd.DataFrame(results)

output_file = REPORT_DIR / "null_validation_report.xlsx"
report.to_excel(output_file, index=False)

print("\nNULL VALIDATION SUMMARY")
print(report.groupby("status").size())
print(f"\nReport saved: {output_file}")
