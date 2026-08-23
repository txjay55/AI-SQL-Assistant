import sqlite3
from faker import Faker
import random

fake = Faker()

connection = sqlite3.connect("database/company.db")
cursor = connection.cursor()

categories = [
    "Electronics",
    "Books",
    "Clothing",
    "Sports",
    "Furniture"
]

products = []

for _ in range(1000):
    products.append(
        (
            fake.catch_phrase(),
            random.choice(categories),
            round(random.uniform(100, 10000), 2)
        )
    )

cursor.executemany(
    """
    INSERT INTO products
    (product_name, category, price)
    VALUES (?, ?, ?)
    """,
    products
)

connection.commit()
connection.close()

print("1,000 products inserted successfully!")