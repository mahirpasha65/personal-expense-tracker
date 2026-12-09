
import sqlite3
import pandas as pd
from database import DB_PATH


def set_budget(month, category, amount):

    if amount <= 0:
        raise ValueError("Budget must be greater than zero.")

    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
        INSERT INTO budgets (month, category, amount)
        VALUES (?, ?, ?)
        ON CONFLICT(month, category)
        DO UPDATE SET amount = excluded.amount
    """, (month, category, amount))

    conn.commit()
    conn.close()

    return "Budget saved successfully!"


def get_budgets(month):

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        "SELECT category, amount FROM budgets WHERE month = ?",
        conn,
        params=(month,)
    )

    conn.close()

    return df


def get_budget_summary(month, transactions):

    budgets = get_budgets(month)

    if budgets.empty:
        return budgets

    if transactions.empty:
        budgets["spent"] = 0.0

    else:
        data = transactions.copy()

        data["Date"] = pd.to_datetime(
            data["Date"], errors="coerce"
        )

        data["Amount"] = pd.to_numeric(
            data["Amount"], errors="coerce"
        )

        expenses = data[
            (data["Type"] == "Expense") &
            (data["Date"].dt.strftime("%Y-%m") == month)
        ]

        spent = (
            expenses.groupby("Category")["Amount"]
            .sum()
            .reset_index()
            .rename(columns={
                "Category": "category",
                "Amount": "spent"
            })
        )

        budgets = budgets.merge(
            spent,
            on="category",
            how="left"
        )

        budgets["spent"] = budgets["spent"].fillna(0.0)

    budgets["remaining"] = (
        budgets["amount"] - budgets["spent"]
    )

    budgets["percentage"] = (
        budgets["spent"] / budgets["amount"] * 100
    )

    return budgets
