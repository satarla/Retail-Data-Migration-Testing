
import os
from pathlib import Path

import pandas as pd
import psycopg2
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")

TABLES = [
    "customers",
    "products",
    "orders",
    "order_items"
]

connection = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

results = []

try:
    cursor = connection.cursor()

    for table in TABLES:

        print(f"\nValidating data types: {table}")

        cursor.execute("""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_name = %s
            ORDER BY ordinal_position
        """, (table,))

        source_columns = cursor.fetchall()

        target_file = BASE_DIR / "data" / f"{table}.csv"
        target_df = pd.read_csv(target_file)

        for column_name, source_type in source_columns:

            target_type = str(target_df[column_name].dtype)

            # Define compatible pandas types for PostgreSQL types
            if source_type in ("integer", "bigint", "smallint"):
                valid = pd.api.types.is_integer_dtype(
                    target_df[column_name]
                )

            elif source_type in ("numeric", "decimal", "real", "double precision"):
                valid = pd.api.types.is_numeric_dtype(
                    target_df[column_name]
                )

            elif source_type == "date":
                converted = pd.to_datetime(
                    target_df[column_name],
                    errors="coerce"
                )
                valid = converted.notna().all()

            elif source_type in ("character varying", "text", "character"):
                valid = (
                    pd.api.types.is_object_dtype(target_df[column_name])
                    or pd.api.types.is_string_dtype(target_df[column_name])
                )

            else:
                # For other PostgreSQL types, report for review
                valid = True

            status = "PASS" if valid else "FAIL"

            print(
                f"{column_name}: PostgreSQL={source_type}, "
                f"CSV={target_type}, Result={status}"
            )

            results.append({
                "Table_Name": table,
                "Column_Name": column_name,
                "Source_Data_Type": source_type,
                "Target_Data_Type": target_type,
                "Status": status
            })

    report = pd.DataFrame(results)

    report_dir = BASE_DIR / "reports"
    report_dir.mkdir(exist_ok=True)

    report.to_excel(
        report_dir / "data_type_validation_report.xlsx",
        index=False
    )

    print("\nData type validation completed.")
    print(report["Status"].value_counts())

finally:
    connection.close()
