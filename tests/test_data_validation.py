import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()

connection = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

tables = ["customers", "products", "orders", "order_items"]

os.makedirs("reports", exist_ok=True)

results = []

for table in tables:

    source_df = pd.read_sql_query(
        f"SELECT * FROM {table} ORDER BY 1",
        connection
    )

    target_df = pd.read_csv(f"data/{table}.csv")
    target_df = target_df[source_df.columns]

    source_count = len(source_df)
    target_count = len(target_df)

    count_status = (
        "PASS" if source_count == target_count else "FAIL"
    )

    value_status = (
        "PASS" if source_df.equals(target_df) else "FAIL"
    )

    results.append({
        "Table": table,
        "Source_Count": source_count,
        "Target_Count": target_count,
        "Count_Status": count_status,
        "Value_Status": value_status
    })

    print(f"\nTable: {table}")
    print(f"Source Count: {source_count}")
    print(f"Target Count: {target_count}")
    print(f"Count Validation: {count_status}")
    print(f"Value Validation: {value_status}")

connection.close()

report = pd.DataFrame(results)
report.to_excel(
    "reports/validation_report.xlsx",
    index=False
)

print("\nValidation report generated successfully!")