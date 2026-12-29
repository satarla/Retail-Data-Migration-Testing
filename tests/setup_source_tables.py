
import os
import psycopg2
from pathlib import Path
from dotenv import load_dotenv

project_dir = Path(__file__).resolve().parents[1]
load_dotenv(project_dir / ".env")

connection = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

try:
    cursor = connection.cursor()

    # 1. Customers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INT PRIMARY KEY,
            customer_name VARCHAR(100),
            city VARCHAR(50),
            email VARCHAR(100),
            created_date DATE
        )
    """)

    # 2. Products table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INT PRIMARY KEY,
            product_name VARCHAR(100),
            category VARCHAR(50),
            price NUMERIC(12,2)
        )
    """)

    # 3. Orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INT PRIMARY KEY,
            customer_id INT REFERENCES customers(customer_id),
            order_date DATE,
            status VARCHAR(30)
        )
    """)

    # 4. Order items table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            item_id INT PRIMARY KEY,
            order_id INT REFERENCES orders(order_id),
            product_id INT REFERENCES products(product_id),
            quantity INT,
            unit_price NUMERIC(12,2)
        )
    """)

    # Insert customers
    cursor.executemany("""
        INSERT INTO customers VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (customer_id) DO NOTHING
    """, [
        (1, 'Arun', 'Bangalore', 'arun@gmail.com', '2026-01-01'),
        (2, 'Ravi', 'Chennai', 'ravi@gmail.com', '2026-01-02'),
        (3, 'Priya', 'Hyderabad', 'priya@gmail.com', '2026-01-03'),
        (4, 'Kiran', 'Mumbai', 'kiran@gmail.com', '2026-01-04')
    ])

    # Insert products
    cursor.executemany("""
        INSERT INTO products VALUES (%s, %s, %s, %s)
        ON CONFLICT (product_id) DO NOTHING
    """, [
        (101, 'Laptop', 'Electronics', 50000),
        (102, 'Mobile', 'Electronics', 20000),
        (103, 'Chair', 'Furniture', 5000)
    ])

    # Insert orders
    cursor.executemany("""
        INSERT INTO orders VALUES (%s, %s, %s, %s)
        ON CONFLICT (order_id) DO NOTHING
    """, [
        (1001, 1, '2026-02-01', 'completed'),
        (1002, 2, '2026-02-02', 'completed'),
        (1003, 3, '2026-02-03', 'pending'),
        (1004, 4, '2026-02-04', 'completed')
    ])

    # Insert order items
    cursor.executemany("""
        INSERT INTO order_items VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (item_id) DO NOTHING
    """, [
        (1, 1001, 101, 1, 50000),
        (2, 1001, 102, 2, 20000),
        (3, 1002, 103, 2, 5000),
        (4, 1003, 102, 1, 20000),
        (5, 1004, 101, 1, 50000)
    ])

    connection.commit()

    print("Retail source tables created successfully!")

    for table in ["customers", "products", "orders", "order_items"]:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        print(f"{table}: {cursor.fetchone()[0]} records")

    cursor.close()

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()

