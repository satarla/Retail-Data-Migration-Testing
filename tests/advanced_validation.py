
import os
from pathlib import Path
from datetime import date, datetime
from decimal import Decimal
import numbers

import pandas as pd
import psycopg2
from dotenv import load_dotenv


# --------------------------------
# 1. TABLES AND PRIMARY KEYS
# --------------------------------

TABLES = {
    "customers": "customer_id",
    "products": "product_id",
    "orders": "order_id",
    "order_items": "item_id",
}


# --------------------------------
# 2. ADD VALIDATION RESULT
# --------------------------------

def add_result(results, test, table, details, status):
    results.append({
        "Test_Name": test,
        "Table_Name": table,
        "Details": details,
        "Status": status
    })


# --------------------------------
# 3. COMPARE RECORD IDS
# --------------------------------

def compare_records(source_df, target_df, primary_key):

    source_ids = set(source_df[primary_key].dropna())
    target_ids = set(target_df[primary_key].dropna())

    missing_records = source_ids - target_ids
    extra_records = target_ids - source_ids

    return missing_records, extra_records


# --------------------------------
# 4. NORMALIZE COLUMN VALUES
# --------------------------------

def normalize_value(value):

    if pd.isna(value):
        return None

    if isinstance(value, (pd.Timestamp, datetime, date)):
        return value.isoformat()[:10]

    if isinstance(value, (numbers.Number, Decimal)):
        return Decimal(str(value)).normalize()

    return str(value).strip()


# --------------------------------
# 5. COLUMN LEVEL VALIDATION
# --------------------------------

def compare_column_values(source_df, target_df, primary_key):

    common_columns = [
        column for column in source_df.columns
        if column in target_df.columns and column != primary_key
    ]

    source_data = source_df.set_index(primary_key)
    target_data = target_df.set_index(primary_key)

    common_ids = set(source_data.index) & set(target_data.index)

    mismatches = []

    for column in common_columns:

        mismatch_ids = []

        for record_id in common_ids:

            source_value = normalize_value(
                source_data.at[record_id, column]
            )

            target_value = normalize_value(
                target_data.at[record_id, column]
            )

            if source_value != target_value:
                mismatch_ids.append(record_id)

        mismatches.append({
            "Column_Name": column,
            "Mismatch_Count": len(mismatch_ids),
            "Mismatch_IDs": sorted(mismatch_ids, key=str)
        })

    return mismatches


# --------------------------------
# 6. MAIN VALIDATION PROCESS
# --------------------------------

def main():

    project_dir = Path(__file__).resolve().parents[1]

    load_dotenv(project_dir / ".env")

    required_settings = [
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD"
    ]

    missing_settings = [
        setting for setting in required_settings
        if not os.getenv(setting)
    ]

    if missing_settings:
        raise RuntimeError(
            f"Missing database settings: {missing_settings}"
        )

    data_dir = project_dir / "data"
    report_dir = project_dir / "reports"

    report_dir.mkdir(parents=True, exist_ok=True)

    results = []

    # Connect to PostgreSQL
    connection = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    try:

        # Loop through all tables
        for table, primary_key in TABLES.items():

            print(f"\nValidating table: {table}")

            csv_path = data_dir / f"{table}.csv"

            # Check CSV file
            if not csv_path.exists():

                add_result(
                    results,
                    "File Check",
                    table,
                    f"CSV file not found: {csv_path.name}",
                    "FAIL"
                )

                print("CSV file missing. Skipping table.")
                continue

            # Read source data
            source = pd.read_sql_query(
                f'SELECT * FROM "{table}"',
                connection
            )

            # Read target CSV
            target = pd.read_csv(csv_path)

            # Primary key check
            if (
                primary_key not in source.columns
                or primary_key not in target.columns
            ):

                add_result(
                    results,
                    "Primary Key Check",
                    table,
                    f"Primary key missing: {primary_key}",
                    "FAIL"
                )

                continue

            # 1. Duplicate check
            duplicates = int(
                target[primary_key].duplicated().sum()
            )

            add_result(
                results,
                "Duplicate Check",
                table,
                f"Duplicate records: {duplicates}",
                "PASS" if duplicates == 0 else "FAIL"
            )

            # 2. NULL check
            null_count = int(
                target.isnull().sum().sum()
            )

            add_result(
                results,
                "NULL Check",
                table,
                f"Target NULL values: {null_count}",
                "PASS" if null_count == 0 else "FAIL"
            )

            # 3. Record count check
            source_count = len(source)
            target_count = len(target)

            add_result(
                results,
                "Record Count",
                table,
                f"Source: {source_count}, Target: {target_count}",
                "PASS" if source_count == target_count else "FAIL"
            )

            # 4. Schema validation
            source_columns = list(source.columns)
            target_columns = list(target.columns)

            schema_match = (
                source_columns == target_columns
            )

            add_result(
                results,
                "Schema Validation",
                table,
                (
                    f"Source columns: {source_columns}; "
                    f"Target columns: {target_columns}"
                ),
                "PASS" if schema_match else "FAIL"
            )

            # 5. Missing and extra records
            missing, extra = compare_records(
                source,
                target,
                primary_key
            )

            add_result(
                results,
                "Missing Records",
                table,
                f"Missing IDs: {sorted(missing, key=str)}",
                "PASS" if not missing else "FAIL"
            )

            add_result(
                results,
                "Extra Records",
                table,
                f"Extra IDs: {sorted(extra, key=str)}",
                "PASS" if not extra else "FAIL"
            )

            # 6. Column-level validation
            column_results = compare_column_values(
                source,
                target,
                primary_key
            )

            for result in column_results:

                add_result(
                    results,
                    f"Column Validation: {result['Column_Name']}",
                    table,
                    (
                        f"Mismatch count: {result['Mismatch_Count']}; "
                        f"Mismatch IDs: {result['Mismatch_IDs']}"
                    ),
                    "PASS" if result["Mismatch_Count"] == 0 else "FAIL"
                )

            # Print table summary
            total_mismatches = sum(
                item["Mismatch_Count"]
                for item in column_results
            )

            print(f"Source records: {source_count}")
            print(f"Target records: {target_count}")
            print(f"Missing records: {len(missing)}")
            print(f"Extra records: {len(extra)}")
            print(f"Column mismatches: {total_mismatches}")

            print(f"{table}: validation completed")

    finally:
        connection.close()

    # --------------------------------
    # 7. GENERATE EXCEL REPORT
    # --------------------------------

    report_path = (
        report_dir / "advanced_validation_report.xlsx"
    )

    report_df = pd.DataFrame(results)

    summary_df = (
        report_df.groupby("Status")
        .size()
        .reset_index(name="Total_Tests")
    )

    with pd.ExcelWriter(report_path, engine="openpyxl") as writer:

        report_df.to_excel(
            writer,
            sheet_name="Validation Results",
            index=False
        )

        summary_df.to_excel(
            writer,
            sheet_name="Summary",
            index=False
        )

    print("\n================================")
    print("VALIDATION COMPLETED")
    print("================================")

    print(report_df["Status"].value_counts())

    print(f"\nExcel report generated:")
    print(report_path)


# --------------------------------
# 8. EXECUTE PROGRAM
# --------------------------------

if __name__ == "__main__":
    main()
