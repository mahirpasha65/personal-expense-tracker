
from database import DB_PATH
import sqlite3

# 1. ADD TRANSACTION
def add_transaction(date, transaction_type, category, amount, description=""):

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if transaction_type not in ("Income", "Expense"):
        raise ValueError("Invalid transaction type.")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO transactions
        (date, type, category, amount, description)
        VALUES (?, ?, ?, ?, ?)
    """, (date, transaction_type, category, amount, description))

    conn.commit()
    conn.close()

    return "Transaction added successfully!"

# 2. VIEW TRANSACTIONS
def get_transactions():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM transactions
        ORDER BY date DESC, id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records

# 3. UPDATE TRANSACTION
def update_transaction(transaction_id, date, transaction_type,
                       category, amount, description=""):

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if transaction_type not in ("Income", "Expense"):
        raise ValueError("Invalid transaction type.")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE transactions
        SET date=?, type=?, category=?, amount=?, description=?
        WHERE id=?
    """, (date, transaction_type, category, amount,
          description, transaction_id))

    updated = cursor.rowcount

    conn.commit()
    conn.close()

    return updated > 0

# 4. DELETE TRANSACTION
def delete_transaction(transaction_id):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM transactions WHERE id=?
    """, (transaction_id,))

    deleted = cursor.rowcount

    conn.commit()
    conn.close()

    return deleted > 0