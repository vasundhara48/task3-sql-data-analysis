"""
generate_data.py
Creates a synthetic Ecommerce SQL Database (ecommerce.db) with realistic
looking data for customers, products, orders and order_items.
"""

import sqlite3
import random
from datetime import date, timedelta

random.seed(42)

DB_PATH = "ecommerce.db"

FIRST_NAMES = ["Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh",
               "Ananya", "Diya", "Ishita", "Kavya", "Myra", "Saanvi", "Anaya",
               "Rohan", "Kabir", "Neha", "Priya", "Rahul", "Simran"]
LAST_NAMES = ["Sharma", "Verma", "Gupta", "Singh", "Kumar", "Patel", "Yadav",
              "Mishra", "Reddy", "Nair", "Iyer", "Chopra", "Malhotra", "Das"]
CITIES = ["Delhi", "Mumbai", "Bengaluru", "Pune", "Hyderabad", "Chennai",
          "Kolkata", "Jaipur", "Lucknow", "Ahmedabad"]

CATEGORIES = {
    "Electronics": ["Wireless Earbuds", "Bluetooth Speaker", "Smartwatch",
                     "Power Bank", "USB-C Cable", "Laptop Stand", "Webcam"],
    "Fashion": ["Cotton T-Shirt", "Denim Jacket", "Running Shoes", "Backpack",
                "Sunglasses", "Leather Wallet", "Formal Shirt"],
    "Home & Kitchen": ["Non-stick Pan", "Electric Kettle", "LED Desk Lamp",
                        "Storage Box Set", "Ceramic Mug Set", "Vacuum Flask"],
    "Books": ["Mystery Novel", "Self-Help Guide", "Cook Book",
              "History Book", "Sci-Fi Novel"],
    "Sports": ["Yoga Mat", "Dumbbell Set", "Cricket Bat", "Football",
               "Skipping Rope"],
}

STATUSES = ["Delivered", "Delivered", "Delivered", "Shipped", "Processing",
            "Cancelled"]


def random_date(start, end):
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))


def build_customers(n=60):
    customers = []
    start = date(2023, 1, 1)
    end = date(2025, 12, 31)
    for i in range(1, n + 1):
        fn = random.choice(FIRST_NAMES)
        ln = random.choice(LAST_NAMES)
        name = f"{fn} {ln}"
        email = f"{fn.lower()}.{ln.lower()}{i}@example.com"
        city = random.choice(CITIES)
        signup = random_date(start, end)
        customers.append((i, name, email, city, signup.isoformat()))
    return customers


def build_products():
    products = []
    pid = 1
    for category, items in CATEGORIES.items():
        for item in items:
            price = round(random.uniform(150, 6000), 2)
            products.append((pid, item, category, price))
            pid += 1
    return products


def build_orders_and_items(customers, products, n_orders=250):
    orders = []
    order_items = []
    start = date(2024, 1, 1)
    end = date(2025, 12, 31)
    oi_id = 1
    for oid in range(1, n_orders + 1):
        # small % of customers churn / never order -> pick with skew
        cust = random.choice(customers)
        order_date = random_date(start, end)
        status = random.choice(STATUSES)
        orders.append((oid, cust[0], order_date.isoformat(), status))

        n_items = random.randint(1, 4)
        chosen_products = random.sample(products, n_items)
        for prod in chosen_products:
            qty = random.randint(1, 5)
            unit_price = prod[3]
            order_items.append((oi_id, oid, prod[0], qty, unit_price))
            oi_id += 1
    return orders, order_items


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript(open("schema.sql").read())

    customers = build_customers()
    products = build_products()
    orders, order_items = build_orders_and_items(customers, products)

    cur.executemany(
        "INSERT INTO customers (customer_id, name, email, city, signup_date) VALUES (?,?,?,?,?)",
        customers)
    cur.executemany(
        "INSERT INTO products (product_id, product_name, category, price) VALUES (?,?,?,?)",
        products)
    cur.executemany(
        "INSERT INTO orders (order_id, customer_id, order_date, status) VALUES (?,?,?,?)",
        orders)
    cur.executemany(
        "INSERT INTO order_items (order_item_id, order_id, product_id, quantity, unit_price) VALUES (?,?,?,?,?)",
        order_items)

    conn.commit()
    print(f"Inserted {len(customers)} customers, {len(products)} products, "
          f"{len(orders)} orders, {len(order_items)} order_items.")
    conn.close()


if __name__ == "__main__":
    main()
