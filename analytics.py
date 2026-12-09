
import pandas as pd
import plotly.express as px


def prepare_data(df):
    """Clean and prepare transaction data."""

    data = df.copy()

    if data.empty:
        return data

    data["Date"] = pd.to_datetime(
        data["Date"], errors="coerce"
    )

    data["Amount"] = pd.to_numeric(
        data["Amount"], errors="coerce"
    )

    data = data.dropna(subset=["Date", "Amount"])

    data["Month"] = data["Date"].dt.to_period("M").astype(str)

    return data


def category_analysis(df):

    data = prepare_data(df)

    expenses = data[data["Type"] == "Expense"]

    if expenses.empty:
        return None

    category_data = (
        expenses.groupby("Category")["Amount"]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        category_data,
        names="Category",
        values="Amount",
        hole=0.45,
        title="Expense Distribution by Category"
    )

    return fig


def monthly_analysis(df):

    data = prepare_data(df)

    if data.empty:
        return None

    monthly_data = (
        data.groupby(["Month", "Type"])["Amount"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        monthly_data,
        x="Month",
        y="Amount",
        color="Type",
        barmode="group",
        title="Monthly Income vs Expenses",
        labels={
            "Month": "Month",
            "Amount": "Amount (₹)",
            "Type": "Transaction Type"
        }
    )

    return fig


def spending_trend(df):

    data = prepare_data(df)

    expenses = data[data["Type"] == "Expense"].copy()

    if expenses.empty:
        return None

    daily_data = (
        expenses.groupby("Date")["Amount"]
        .sum()
        .reset_index()
        .sort_values("Date")
    )

    fig = px.line(
        daily_data,
        x="Date",
        y="Amount",
        markers=True,
        title="Daily Spending Trend",
        labels={"Amount": "Spending (₹)"}
    )

    return fig


def generate_insights(df):

    data = prepare_data(df)

    expenses = data[data["Type"] == "Expense"]

    if expenses.empty:
        return ["No expense data available yet."]

    insights = []

    total_expense = expenses["Amount"].sum()

    category_totals = (
        expenses.groupby("Category")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )

    top_category = category_totals.index[0]
    top_amount = category_totals.iloc[0]

    percentage = (top_amount / total_expense) * 100

    insights.append(
        f"Your highest spending category is {top_category} "
        f"with ₹{top_amount:,.2f} ({percentage:.1f}% of expenses)."
    )

    monthly = (
        expenses.groupby("Month")["Amount"]
        .sum()
        .sort_index()
    )

    if len(monthly) >= 2:

        previous = monthly.iloc[-2]
        current = monthly.iloc[-1]

        if previous > 0:
            change = ((current - previous) / previous) * 100

            if change > 0:
                insights.append(
                    f"Your expenses increased by {change:.1f}% "
                    "compared with the previous recorded month."
                )

            elif change < 0:
                insights.append(
                    f"Your expenses decreased by {abs(change):.1f}% "
                    "compared with the previous recorded month."
                )

            else:
                insights.append(
                    "Your expenses remained unchanged from the previous month."
                )

    insights.append(
        f"Your total recorded expenses are ₹{total_expense:,.2f}."
    )

    return insights
