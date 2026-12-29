
import pandas as pd
from pathlib import Path
from numbers import Number

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

# --------------------------------------------------
# 2. TABLE CONFIGURATION
# --------------------------------------------------

tables = {
    "customers": {
        "primary_key": "customer_id"
    },
    "products": {
        "primary_key": "product_id"
    },
    "orders": {
        "primary_key": "order_id"
    },
    "order_items": {
        "primary_key": "item_id"
    }
}

all_results = []

# --------------------------------------------------
# 3. VALUE COMPARISON FUNCTION
# --------------------------------------------------

def compare_values(source_value, target_value):

    # Both values are NULL
    if pd.isna(source_value) and pd.isna(target_value):
        return "PASS"

    # Only one value is NULL
    if pd.isna(source_value) or pd.isna(target_value):
        return "FAIL"

    # Compare numeric values
    if isinstance(source_value, Number) and isinstance(target_value, Number):
        return (
            "PASS"
            if abs(float(source_value) - float(target_value)) < 0.000001
            else "FAIL"
        )

    # Compare text values
    source_text = str(source_value).strip()
    target_text = str(target_value).strip()

    if source_text == target_text:
        return "PASS"

    # Handle numeric values represented as strings
    try:
        source_num = float(source_text)
        target_num = float(target_text)

        if abs(source_num - target_num) < 0.000001:
            return "PASS"

    except (ValueError, TypeError):
        pass

    return "FAIL"


# --------------------------------------------------
# 4. SOURCE-TO-TARGET VALIDATION
# --------------------------------------------------

for table, config in tables.items():

    primary_key = config["primary_key"]

    source_file = DATA_DIR / f"{table}.csv"
    target_file = DATA_DIR / f"target_{table}.csv"

    print(f"\nValidating {table}...")

    # Check files
    if not source_file.exists():
        print(f"ERROR: Source file missing: {source_file}")
        continue

    if not target_file.exists():
        print(f"ERROR: Target file missing: {target_file}")
        continue

    # Read CSV files
    source = pd.read_csv(source_file)
    target = pd.read_csv(target_file)

    # Normalize column names
    source.columns = source.columns.str.strip().str.lower()
    target.columns = target.columns.str.strip().str.lower()

    # Remove Databricks rescued data column
    target = target.drop(
        columns=["_rescued_data"],
        errors="ignore"
    )

    # Check primary key
    if primary_key not in source.columns:
        print(f"ERROR: {primary_key} missing in source")
        continue

    if primary_key not in target.columns:
        print(f"ERROR: {primary_key} missing in target")
        continue

    # Check duplicate primary keys
    if source[primary_key].duplicated().any():
        print(f"ERROR: Duplicate primary keys in source {table}")
        continue

    if target[primary_key].duplicated().any():
        print(f"ERROR: Duplicate primary keys in target {table}")
        continue

    # Find common columns
    common_columns = [
        col for col in source.columns
        if col in target.columns and col != primary_key
    ]

    # Find columns missing from either side
    source_only_columns = [
        col for col in source.columns if col not in target.columns
    ]

    target_only_columns = [
        col for col in target.columns if col not in source.columns
    ]

    for col in source_only_columns:
        all_results.append({
            "table": table,
            "primary_key": "N/A",
            "column": col,
            "source_value": "Column exists",
            "target_value": "Column missing",
            "status": "SCHEMA_MISMATCH"
        })

    for col in target_only_columns:
        all_results.append({
            "table": table,
            "primary_key": "N/A",
            "column": col,
            "source_value": "Column missing",
            "target_value": "Column exists",
            "status": "SCHEMA_MISMATCH"
        })

    # Merge source and target
    comparison = source.merge(
        target,
        on=primary_key,
        how="outer",
        suffixes=("_source", "_target"),
        indicator=True
    )

    # Record counts
    print(f"Source count: {len(source)}")
    print(f"Target count: {len(target)}")
    print(f"Common columns: {len(common_columns)}")

    # Compare records
    for _, row in comparison.iterrows():

        record_id = row[primary_key]

        if row["_merge"] == "left_only":

            all_results.append({
                "table": table,
                "primary_key": record_id,
                "column": "RECORD",
                "source_value": "Present",
                "target_value": "Missing",
                "status": "MISSING_IN_TARGET"
            })

            continue

        if row["_merge"] == "right_only":

            all_results.append({
                "table": table,
                "primary_key": record_id,
                "column": "RECORD",
                "source_value": "Missing",
                "target_value": "Present",
                "status": "EXTRA_IN_TARGET"
            })

            continue

        for col in common_columns:

            source_value = row[f"{col}_source"]
            target_value = row[f"{col}_target"]

            status = compare_values(
                source_value,
                target_value
            )

            all_results.append({
                "table": table,
                "primary_key": record_id,
                "column": col,
                "source_value": source_value,
                "target_value": target_value,
                "status": status
            })


# --------------------------------------------------
# 5. GENERATE EXCEL REPORT
# --------------------------------------------------

if all_results:

    report = pd.DataFrame(all_results)

    output_file = (
        REPORT_DIR / "full_source_target_validation.xlsx"
    )

    with pd.ExcelWriter(output_file) as writer:

        report.to_excel(
            writer,
            sheet_name="Detailed Results",
            index=False
        )

        summary = (
            report.groupby(["table", "status"])
            .size()
            .unstack(fill_value=0)
            .reset_index()
        )

        summary.to_excel(
            writer,
            sheet_name="Validation Summary",
            index=False
        )

    print("\n================================")
    print("OVERALL VALIDATION SUMMARY")
    print("================================")

    print(report["status"].value_counts())

    print("\nTable-wise validation summary:")

    print(summary.to_string(index=False))

    print(f"\nReport saved: {output_file}")

else:

    print("\nNo validation results generated.")
