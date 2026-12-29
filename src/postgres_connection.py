import psycopg2

try:
    connection = psycopg2.connect(
        host="localhost",
        port="5432",
        database="postgres",
        user="postgres",
        password="123456789"
    )

    print("PostgreSQL connected successfully!")

    cursor = connection.cursor()
    cursor.execute("SELECT version();")

    result = cursor.fetchone()
    print("PostgreSQL version:", result[0])

    cursor.close()
    connection.close()

except Exception as error:
    print("Database connection failed:", error)
