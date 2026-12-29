import os
import psycopg2
from dotenv import load_dotenv
from pathlib import Path

project_dir = Path(__file__).resolve().parents[1]
load_dotenv(project_dir / ".env")

print("Connecting to PostgreSQL...")

connection = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

cursor = connection.cursor()

cursor.execute("SELECT current_database(), current_schema()")
print("Database:", cursor.fetchone())

cursor.execute("""
    SELECT table_schema, table_name
    FROM information_schema.tables
    WHERE table_type = 'BASE TABLE'
    ORDER BY table_schema, table_name
""")

print("\nAvailable tables:")

for table in cursor.fetchall():
    print(table)

cursor.close()
connection.close()

print("\nDatabase check completed!")