
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

TABLES = {
    "customers": "customer_id",
    "products": "product_id",
    "orders": "order_id",
    "order_items": "item_id"
}

results = []

for table, primary_key in TABLES.items():

    print(f"\nValidating primary key: {table}")

    source_file = DATA_DIR / f"{table}.csv"
    target_file = DATA_DIR / f"target_{table}.csv"

    source = pd.read_csv(source_file)
    target = pd.read_csv(target_file)

    source.columns = source.columns.str.strip().str.lower()
    target.columns = target.columns.str.strip().str.lower()

    source[primary_key] = source[primary_key].astype("string").str.strip()
    target[primary_key] = target[primary_key].astype("string").str.strip()

    source_nulls = source[primary_key].isna().sum()
    target_nulls = target[primary_key].isna().sum()

    source_duplicates = source[primary_key].duplicated().sum()
    target_duplicates = target[primary_key].duplicated().sum()

    source_keys = set(source[primary_key].dropna())
    target_keys = set(target[primary_key].dropna())

    missing_keys = source_keys - target_keys
    extra_keys = target_keys - source_keys

    checks = [
        ("Source NULL Keys", source_nulls),
        ("Target NULL Keys", target_nulls),
        ("Source Duplicate Keys", source_duplicates),
        ("Target Duplicate Keys", target_duplicates),
        ("Missing Target Keys", len(missing_keys)),
        ("Extra Target Keys", len(extra_keys))
    ]

    for check_name, count in checks:
        status = "PASS" if count == 0 else "FAIL"

        results.append({
            "table": table,
            "primary_key": primary_key,
            "check": check_name,
            "count": count,
            "status": status
        })

        print(f"{check_name}: {count} - {status}")

report = pd.DataFrame(results)

output_file = REPORT_DIR / "primary_key_validation_report.xlsx"
report.to_excel(output_file, index=False)

print("\n==============================")
print("PRIMARY KEY VALIDATION SUMMARY")
print("==============================")
print(report.groupby("status").size())
print(f"\nReport saved: {output_file}")
