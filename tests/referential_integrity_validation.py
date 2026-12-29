
import os
from pathlib import Path

import pandas as pd
import psycopg2
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

FOREIGN_KEYS = [
    ("orders", "customer_id", "customers", "customer_id"),
    ("order_items", "order_id", "orders", "order_id"),
    ("order_items", "product_id", "products", "product_id")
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

    for child_table, child_column, parent_table, parent_column in FOREIGN_KEYS:

        print(f"\nValidating: {child_table}.{child_column}")

        query = f"""
            SELECT COUNT(*)
            FROM "{child_table}" child
            LEFT JOIN "{parent_table}" parent
            ON child."{child_column}" = parent."{parent_column}"
            WHERE child."{child_column}" IS NOT NULL
            AND parent."{parent_column}" IS NULL
        """

        cursor.execute(query)
        orphan_count = cursor.fetchone()[0]

        status = "PASS" if orphan_count == 0 else "FAIL"

        print(f"Orphan records: {orphan_count}")
        print(f"Result: {status}")

        results.append({
            "Child_Table": child_table,
            "Child_Column": child_column,
            "Parent_Table": parent_table,
            "Parent_Column": parent_column,
            "Orphan_Record_Count": orphan_count,
            "Status": status
        })

    report = pd.DataFrame(results)

    report_dir = BASE_DIR / "reports"
    report_dir.mkdir(exist_ok=True)

    report.to_excel(
        report_dir / "referential_integrity_report.xlsx",
        index=False
    )

    print("\nReferential integrity validation completed.")
    print(report["Status"].value_counts())

finally:
    connection.close()
