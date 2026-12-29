
import os
import pandas as pd
import psycopg2
from pathlib import Path
from dotenv import load_dotenv

# Project directory
project_dir = Path(__file__).resolve().parents[1]

# Load database settings
load_dotenv(project_dir / ".env")

# Create data folder
data_dir = project_dir / "data"
data_dir.mkdir(parents=True, exist_ok=True)

# Connect to PostgreSQL
connection = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

tables = ["customers", "products", "orders", "order_items"]

try:
    for table in tables:

        query = f'SELECT * FROM "{table}"'

        df = pd.read_sql_query(query, connection)

        output_file = data_dir / f"{table}.csv"

        df.to_csv(output_file, index=False)

        print(f"{table}: {len(df)} records extracted")

finally:
    connection.close()

print("\nData extraction completed successfully!")
