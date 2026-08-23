import sqlite3
from faker import Faker
import random

fake = Faker()

connection = sqlite3.connect("database/company.db")
cursor = connection.cursor()


# =========================
# CUSTOMERS
# =========================

customers = []

for _ in range(5000):
    customers.append(
        (
            fake.name(),
            fake.unique.email(),
            fake.city()
        )
    )

cursor.executemany(
    """
    INSERT INTO customers
    (customer_name, email, city)
    VALUES (?, ?, ?)
    """,
    customers
)


# =========================
# PRODUCTS
# =========================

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


# =========================
# SAVE & CLOSE
# =========================

connection.commit()
connection.close()

print("5,000 customers and 1,000 products inserted successfully!")