"""
database.py
All SQLite (database) code of the Sales Data Analysis project lives here.
Other files only call these functions and never write SQL themselves.
"""

import random
import sqlite3
from datetime import date, timedelta

DB_NAME = "sales.db"


# ---------------------------------------------------------------
# CONNECTING TO THE DATABASE
# ---------------------------------------------------------------
def connect_db(db_name=DB_NAME):
    """Open the database file and create the sales table if it is missing."""
    conn = sqlite3.connect(db_name)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            date        TEXT    NOT NULL,
            product     TEXT    NOT NULL,
            category    TEXT    NOT NULL,
            quantity    INTEGER NOT NULL,
            unit_price  REAL    NOT NULL,
            total       REAL    NOT NULL
        )
    """)
    conn.commit()
    return conn


# ---------------------------------------------------------------
# ADD, EDIT, DELETE
# ---------------------------------------------------------------
def add_sale(conn, date_text, product, category, quantity, unit_price):
    total = round(quantity * unit_price, 2)
    conn.execute(
        "INSERT INTO sales (date, product, category, quantity, unit_price, total) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (date_text, product, category, quantity, unit_price, total))
    conn.commit()


def update_sale(conn, sale_id, date_text, product, category, quantity, unit_price):
    total = round(quantity * unit_price, 2)
    conn.execute(
        "UPDATE sales SET date=?, product=?, category=?, quantity=?, unit_price=?, total=? "
        "WHERE id=?",
        (date_text, product, category, quantity, unit_price, total, sale_id))
    conn.commit()


def delete_sale(conn, sale_id):
    conn.execute("DELETE FROM sales WHERE id=?", (sale_id,))
    conn.commit()


def delete_all(conn):
    conn.execute("DELETE FROM sales")
    conn.commit()


# ---------------------------------------------------------------
# READING DATA
# ---------------------------------------------------------------
def get_sale(conn, sale_id):
    """Return one record (or None if it does not exist)."""
    return conn.execute(
        "SELECT id, date, product, category, quantity, unit_price, total "
        "FROM sales WHERE id=?", (sale_id,)).fetchone()


def get_sales(conn, category="All"):
    """Return all records, newest first. Optionally only one category."""
    query = ("SELECT id, date, product, category, quantity, unit_price, total FROM sales ")
    if category == "All":
        return conn.execute(query + "ORDER BY date DESC, id DESC").fetchall()
    return conn.execute(
        query + "WHERE category=? ORDER BY date DESC, id DESC", (category,)).fetchall()


def get_totals(conn, month):
    """
    Return (sales of the given month, sales of all time, number of records).
    'month' must look like 2026-12.
    """
    month_total = conn.execute(
        "SELECT SUM(total) FROM sales WHERE substr(date, 1, 7) = ?", (month,)).fetchone()[0] or 0
    all_total = conn.execute("SELECT SUM(total) FROM sales").fetchone()[0] or 0
    count = conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    return month_total, all_total, count


# ---------------------------------------------------------------
# SAMPLE DATA (so the charts can be tried immediately)
# ---------------------------------------------------------------
SAMPLE_PRODUCTS = {
    "Electronics":    [("Mobile Phone", 15000), ("Headphones", 2000),
                       ("Smart Watch", 4000), ("Laptop", 50000)],
    "Grocery":        [("Rice Bag", 600), ("Cooking Oil", 180), ("Tea Pack", 250)],
    "Clothing":       [("T-Shirt", 500), ("Jeans", 1500), ("Jacket", 2500)],
    "Home & Kitchen": [("Mixer Grinder", 3000), ("Bed Sheet", 900), ("Table Lamp", 700)],
    "Stationery":     [("Notebook", 60), ("Pen Box", 120), ("School Bag", 1200)],
}


def load_sample_data(conn, count=200):
    """Add random but realistic-looking sales of the last 12 months."""
    random.seed(42)  # same sample data every time
    start = date.today() - timedelta(days=365)
    categories = list(SAMPLE_PRODUCTS.keys())

    for _ in range(count):
        day = start + timedelta(days=random.randint(0, 365))
        category = random.choice(categories)
        product, base_price = random.choice(SAMPLE_PRODUCTS[category])
        quantity = random.randint(1, 2) if category == "Electronics" else random.randint(1, 10)
        price = round(base_price * random.uniform(0.95, 1.05), 2)
        add_sale(conn, day.isoformat(), product, category, quantity, price)
    return count
