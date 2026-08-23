import sqlite3
import random

connection = sqlite3.connect("database/company.db")
cursor = connection.cursor()

order_items = []

for _ in range(50000):
    order_id = random.randint(1, 40000)
    product_id = random.randint(1, 1000)
    quantity = random.randint(1, 10)

    order_items.append(
        (
            order_id,
            product_id,
            quantity
        )
    )

cursor.executemany(
    """
    INSERT INTO order_items
    (order_id, product_id, quantity)
    VALUES (?, ?, ?)
    """,
    order_items
)

connection.commit()
connection.close()

print("50,000 order items inserted successfully!")