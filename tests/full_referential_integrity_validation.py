
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

RELATIONSHIPS = [
    ("orders", "customer_id", "customers", "customer_id"),
    ("order_items", "order_id", "orders", "order_id"),
    ("order_items", "product_id", "products", "product_id")
]

results = []

for data_type, prefix in [
    ("Source", ""),
    ("Target", "target_")
]:

    print(f"\n========== {data_type} VALIDATION ==========")

    for child_table, fk_column, parent_table, pk_column in RELATIONSHIPS:

        child_file = DATA_DIR / f"{prefix}{child_table}.csv"
        parent_file = DATA_DIR / f"{prefix}{parent_table}.csv"

        child = pd.read_csv(child_file)
        parent = pd.read_csv(parent_file)

        child.columns = child.columns.str.strip().str.lower()
        parent.columns = parent.columns.str.strip().str.lower()

        child_keys = set(
            child[fk_column].dropna().astype(str).str.strip()
        )

        parent_keys = set(
            parent[pk_column].dropna().astype(str).str.strip()
        )

        orphan_keys = child_keys - parent_keys

        orphan_count = child[fk_column].dropna().astype(
            str
        ).str.strip().isin(orphan_keys).sum()

        status = "PASS" if orphan_count == 0 else "FAIL"

        results.append({
            "data_type": data_type,
            "child_table": child_table,
            "foreign_key": fk_column,
            "parent_table": parent_table,
            "primary_key": pk_column,
            "orphan_count": int(orphan_count),
            "status": status
        })

        print(
            f"{child_table}.{fk_column} -> "
            f"{parent_table}.{pk_column}: "
            f"{orphan_count} orphan records - {status}"
        )

report = pd.DataFrame(results)

output_file = REPORT_DIR / "full_referential_integrity_report.xlsx"
report.to_excel(output_file, index=False)

print("\n================================")
print("REFERENTIAL INTEGRITY SUMMARY")
print("================================")
print(report.groupby(["data_type", "status"]).size())
print(f"\nReport saved: {output_file}")
