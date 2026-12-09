
import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


def generate_excel_report(transactions):

    df = transactions.copy()

    summary = pd.DataFrame({
        "Metric": ["Total Income", "Total Expenses", "Balance"],
        "Amount": [
            df[df["Type"] == "Income"]["Amount"].sum(),
            df[df["Type"] == "Expense"]["Amount"].sum(),
            df[df["Type"] == "Income"]["Amount"].sum()
            - df[df["Type"] == "Expense"]["Amount"].sum()
        ]
    })

    file_path = "Smart_Expense_Report.xlsx"

    with pd.ExcelWriter(file_path, engine="openpyxl") as writer:

        df.to_excel(
            writer,
            sheet_name="Transactions",
            index=False
        )

        summary.to_excel(
            writer,
            sheet_name="Summary",
            index=False
        )

        workbook = writer.book

        for worksheet in workbook.worksheets:

            # Format header
            for cell in worksheet[1]:
                cell.font = Font(
                    bold=True,
                    color="FFFFFF"
                )
                cell.fill = PatternFill(
                    "solid",
                    fgColor="1F4E78"
                )
                cell.alignment = Alignment(
                    horizontal="center"
                )

            # Automatically adjust column widths
            for column in worksheet.columns:
                max_length = max(
                    len(str(cell.value or ""))
                    for cell in column
                )

                column_letter = get_column_letter(
                    column[0].column
                )

                worksheet.column_dimensions[
                    column_letter
                ].width = max_length + 4

    return file_path
