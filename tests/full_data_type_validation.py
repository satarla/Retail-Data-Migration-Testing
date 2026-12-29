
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
    print(f"\nValidating data types: {table}")

    source = pd.read_csv(DATA_DIR / f"{table}.csv")
    target = pd.read_csv(DATA_DIR / f"target_{table}.csv")

    source.columns = source.columns.str.strip().str.lower()
    target.columns = target.columns.str.strip().str.lower()

    for column in source.columns:
        if column not in target.columns:
            results.append({
                "table": table,
                "column": column,
                "source_type": str(source[column].dtype),
                "target_type": "NOT FOUND",
                "status": "FAIL"
            })
            print(f"{column}: Missing in target - FAIL")
            continue

        source_type = str(source[column].dtype)
        target_type = str(target[column].dtype)

        # Compare inferred types. Integer and float are
        # treated as compatible numeric types.
        numeric_types = {"int64", "float64"}

        if (
            source_type == target_type
            or (
                source_type in numeric_types
                and target_type in numeric_types
            )
        ):
            status = "PASS"
        else:
            status = "FAIL"

        results.append({
            "table": table,
            "column": column,
            "source_type": source_type,
            "target_type": target_type,
            "status": status
        })

        print(
            f"{column}: {source_type} vs "
            f"{target_type} - {status}"
        )

report = pd.DataFrame(results)

output_file = REPORT_DIR / "full_data_type_validation_report.xlsx"
report.to_excel(output_file, index=False)

print("\nDATA TYPE VALIDATION SUMMARY")
print(report.groupby("status").size())
print(f"\nReport saved: {output_file}")

