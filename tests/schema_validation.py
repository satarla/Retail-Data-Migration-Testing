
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

        print(f"\nValidating schema: {table}")

        cursor.execute(f'SELECT * FROM "{table}" LIMIT 0')

        source_columns = [
            column[0] for column in cursor.description
        ]

        target_file = BASE_DIR / "data" / f"{table}.csv"

        target_columns = list(
            pd.read_csv(target_file, nrows=0).columns
        )

        if source_columns == target_columns:
            status = "PASS"
            print("Schema validation: PASS")
        else:
            status = "FAIL"
            print("Schema validation: FAIL")
            print("Source columns:", source_columns)
            print("Target columns:", target_columns)

        results.append({
            "Table_Name": table,
            "Source_Columns": ", ".join(source_columns),
            "Target_Columns": ", ".join(target_columns),
            "Status": status
        })

    report = pd.DataFrame(results)

    report_dir = BASE_DIR / "reports"
    report_dir.mkdir(exist_ok=True)

    report.to_excel(
        report_dir / "schema_validation_report.xlsx",
        index=False
    )

    print("\nSchema validation completed.")
    print(report["Status"].value_counts())

finally:
    connection.close()
