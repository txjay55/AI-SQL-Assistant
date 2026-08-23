import sqlite3
from faker import Faker

fake = Faker()

connection = sqlite3.connect("database/company.db")
cursor = connection.cursor()

orders = []

for _ in range(20000):
    customer_id = fake.random_int(min=1, max=5000)
    order_date = fake.date_between(
        start_date="-2y",
        end_date="today"
    )

    orders.append(
        (
            customer_id,
            order_date
        )
    )

cursor.executemany(
    """
    INSERT INTO orders
    (customer_id, order_date)
    VALUES (?, ?)
    """,
    orders
)

connection.commit()
connection.close()

print("20,000 orders inserted successfully!")