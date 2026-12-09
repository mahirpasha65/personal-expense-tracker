
import sqlite3
from datetime import date, timedelta

from database import DB_PATH, create_database


def seed_sample_data():

    # Ensure database and tables exist
    create_database()

    transactions = [
        # Previous month
        (-60, "Income", "Salary", 25000, "Monthly salary"),
        (-59, "Expense", "Food", 250, "Lunch"),
        (-57, "Expense", "Travel", 120, "Bus fare"),
        (-55, "Expense", "Shopping", 1500, "Clothing"),
        (-53, "Expense", "Education", 800, "Study materials"),
        (-50, "Income", "Other", 3000, "Freelance work"),
        (-48, "Expense", "Food", 350, "Dinner"),
        (-46, "Expense", "Entertainment", 500, "Movie"),
        (-44, "Expense", "Bills", 1200, "Electricity bill"),
        (-42, "Expense", "Travel", 180, "Cab fare"),

        # Recent month
        (-39, "Expense", "Food", 450, "Groceries"),
        (-37, "Expense", "Health", 700, "Medicines"),
        (-35, "Expense", "Shopping", 2200, "Online shopping"),
        (-33, "Income", "Salary", 25000, "Monthly salary"),
        (-31, "Expense", "Education", 1200, "Course fee"),
        (-29, "Expense", "Food", 300, "Breakfast"),
        (-27, "Expense", "Bills", 900, "Internet bill"),
        (-25, "Expense", "Entertainment", 650, "Weekend outing"),
        (-23, "Expense", "Travel", 250, "Fuel"),
        (-21, "Income", "Other", 4500, "Freelance payment"),

        # Current month
        (-18, "Expense", "Food", 550, "Restaurant"),
        (-16, "Expense", "Shopping", 1800, "Accessories"),
        (-14, "Expense", "Education", 950, "Books"),
        (-12, "Expense", "Health", 400, "Medical checkup"),
        (-10, "Expense", "Bills", 1500, "Mobile and electricity"),
        (-8, "Expense", "Food", 280, "Lunch"),
        (-6, "Expense", "Travel", 150, "Metro fare"),
        (-4, "Expense", "Entertainment", 800, "Event tickets"),
        (-2, "Expense", "Shopping", 650, "Daily essentials"),
        (-1, "Income", "Other", 2500, "Freelance payment"),
    ]

    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.cursor()

        # Prevent duplicate loading
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sample_data_status (
                id INTEGER PRIMARY KEY
            )
        """)

        # Lock database for safe one-time insertion
        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute("""
            SELECT id FROM sample_data_status WHERE id = 1
        """)

        if cursor.fetchone():
            print("Sample data already exists. Skipping insertion.")
            conn.rollback()
            return

        today = date.today()

        for offset, transaction_type, category, amount, description in transactions:

            transaction_date = (
                today + timedelta(days=offset)
            ).isoformat()

            cursor.execute("""
                INSERT INTO transactions
                (date, type, category, amount, description)
                VALUES (?, ?, ?, ?, ?)
            """, (
                transaction_date,
                transaction_type,
                category,
                amount,
                description
            ))

        # Mark sample data as loaded
        cursor.execute("""
            INSERT INTO sample_data_status (id)
            VALUES (1)
        """)

        conn.commit()

        print("30 sample transactions loaded successfully!")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
