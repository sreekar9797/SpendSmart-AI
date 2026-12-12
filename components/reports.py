import streamlit as st
import pandas as pd
import calendar

from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape

from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


# =====================================
# PREPARE SAFE EXPORT DATA
# =====================================

def prepare_export_data(df):

    export_df = df.copy()

    export_df["Date"] = (
        pd.to_datetime(export_df["Date"])
        .dt.strftime("%Y-%m-%d")
    )

    export_df = export_df[
        ["ID", "Date", "Description", "Category", "Amount"]
    ]

    # Prevent spreadsheet formula injection
    for column in ["Description", "Category"]:

        export_df[column] = export_df[column].map(
            lambda value: "'" + str(value)
            if str(value).lstrip().startswith(
                ("=", "+", "-", "@")
            )
            else str(value)
        )

    return export_df


# =====================================
# GENERATE CSV REPORT
# =====================================

def generate_csv(df):

    export_df = prepare_export_data(df)

    return export_df.to_csv(
        index=False
    ).encode("utf-8-sig")


# =====================================
# GENERATE EXCEL REPORT
# =====================================

def generate_excel(
    df, summary_df, category_df
):

    output = BytesIO()

    export_df = prepare_export_data(df)

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        summary_df.to_excel(
            writer,
            sheet_name="Summary",
            index=False
        )

        export_df.to_excel(
            writer,
            sheet_name="Transactions",
            index=False
        )

        category_df.to_excel(
            writer,
            sheet_name="Categories",
            index=False
        )

        # Format all Excel worksheets
        for sheet in writer.sheets.values():

            sheet.freeze_panes = "A2"

            sheet.auto_filter.ref = sheet.dimensions

            for cell in sheet[1]:

                cell.font = Font(
                    bold=True,
                    color="FFFFFF"
                )

                cell.fill = PatternFill(
                    fill_type="solid",
                    fgColor="0F766E"
                )

            # Adjust column widths
            for column in sheet.columns:

                max_length = max(
                    len(str(cell.value or ""))
                    for cell in column
                )

                column_letter = get_column_letter(
                    column[0].column
                )

                sheet.column_dimensions[
                    column_letter
                ].width = min(max_length + 4, 50)

            # Format monetary values
            for cell in sheet[1]:

                if cell.value in [
                    "Amount",
                    "Amount (INR)"
                ]:

                    for row in range(
                        2, sheet.max_row + 1
                    ):

                        sheet.cell(
                            row=row,
                            column=cell.column
                        ).number_format = '#,##0.00'

    return output.getvalue()


# =====================================
# GENERATE PDF REPORT
# =====================================

def generate_pdf(
    df,
    summary_df,
    category_df,
    month_name,
    year
):

    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=35,
        bottomMargin=35
    )

    styles = getSampleStyleSheet()

    elements = []

    # Report heading
    elements.append(
        Paragraph(
            "SpendSmart AI",
            styles["Title"]
        )
    )

    elements.append(
        Paragraph(
            f"Monthly Financial Report - "
            f"{month_name} {year}",
            styles["Heading2"]
        )
    )

    elements.append(
        Paragraph(
            f"Generated on: {date.today()}",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 15))

    # Financial summary
    elements.append(
        Paragraph(
            "Financial Summary",
            styles["Heading2"]
        )
    )

    summary_data = [
        ["Financial Metric", "Amount (INR)"]
    ]

    for _, row in summary_df.iterrows():

        summary_data.append([
            str(row["Metric"]),
            f"{row['Amount (INR)']:,.2f}"
        ])

    summary_table = Table(
        summary_data,
        colWidths=[300, 180],
        repeatRows=1
    )

    table_style = TableStyle([
        (
            "BACKGROUND",
            (0, 0), (-1, 0),
            colors.HexColor("#0F766E")
        ),
        (
            "TEXTCOLOR",
            (0, 0), (-1, 0),
            colors.white
        ),
        (
            "FONTNAME",
            (0, 0), (-1, 0),
            "Helvetica-Bold"
        ),
        (
            "GRID",
            (0, 0), (-1, -1),
            0.5, colors.lightgrey
        ),
        (
            "ROWBACKGROUNDS",
            (0, 1), (-1, -1),
            [colors.white, colors.whitesmoke]
        ),
        (
            "VALIGN",
            (0, 0), (-1, -1),
            "TOP"
        ),
        (
            "BOTTOMPADDING",
            (0, 0), (-1, -1),
            8
        ),
        (
            "FONTSIZE",
            (0, 0), (-1, -1),
            9
        )
    ])

    summary_table.setStyle(table_style)

    elements.append(summary_table)

    elements.append(Spacer(1, 15))

    # Category summary
    elements.append(
        Paragraph(
            "Category-wise Expenses",
            styles["Heading2"]
        )
    )

    category_data = [
        ["Category", "Amount (INR)"]
    ]

    for _, row in category_df.iterrows():

        category_data.append([
            escape(str(row["Category"])),
            f"{row['Amount']:,.2f}"
        ])

    category_table = Table(
        category_data,
        colWidths=[300, 180],
        repeatRows=1
    )

    category_table.setStyle(table_style)

    elements.append(category_table)

    elements.append(Spacer(1, 15))

    # Transaction details
    elements.append(
        Paragraph(
            "Transaction Details",
            styles["Heading2"]
        )
    )

    transaction_data = [
        ["Date", "Description", "Category", "Amount"]
    ]

    for _, row in df.iterrows():

        transaction_data.append([
            pd.to_datetime(
                row["Date"]
            ).strftime("%Y-%m-%d"),

            Paragraph(
                escape(str(row["Description"])),
                styles["Normal"]
            ),

            Paragraph(
                escape(str(row["Category"])),
                styles["Normal"]
            ),

            f"{row['Amount']:,.2f}"
        ])

    transaction_table = Table(
        transaction_data,
        colWidths=[80, 210, 100, 90],
        repeatRows=1
    )

    transaction_table.setStyle(table_style)

    elements.append(transaction_table)

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            "Income and budget are based on "
            "the current application settings.",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 10))

    elements.append(
        Paragraph(
            "Generated by SpendSmart AI",
            styles["Italic"]
        )
    )

    document.build(elements)

    return output.getvalue()


# =====================================
# REPORTS WEBSITE PAGE
# =====================================

def show_reports(df, income, budget):

    st.header("Financial Reports")

    st.caption(
        "Generate and download your monthly "
        "expense reports."
    )

    df = df.copy()

    df["Date"] = pd.to_datetime(df["Date"])

    today = date.today()

    years = sorted(
        set(df["Date"].dt.year.dropna().astype(int))
        | {today.year},
        reverse=True
    )

    col1, col2 = st.columns(2)

    with col1:

        selected_month = st.selectbox(
            "Select Report Month",
            list(range(1, 13)),
            index=today.month - 1,
            format_func=lambda x: calendar.month_name[x]
        )

    with col2:

        selected_year = st.selectbox(
            "Select Report Year",
            years,
            index=years.index(today.year)
        )

    monthly_df = df[
        (df["Date"].dt.month == selected_month)
        &
        (df["Date"].dt.year == selected_year)
    ].copy()

    if monthly_df.empty:

        st.warning(
            "No transactions available for "
            "the selected month."
        )

        return

    # Financial calculations
    total_expenses = float(
        monthly_df["Amount"].sum()
    )

    balance = income - total_expenses

    budget_remaining = budget - total_expenses

    month_name = calendar.month_name[
        selected_month
    ]

    # Financial summary
    st.subheader(
        f"Report for {month_name} {selected_year}"
    )

    m1, m2, m3, m4 = st.columns(4)

    m1.metric(
        "Monthly Income",
        f"₹{income:,.2f}"
    )

    m2.metric(
        "Total Expenses",
        f"₹{total_expenses:,.2f}"
    )

    m3.metric(
        "Remaining Balance",
        f"₹{balance:,.2f}"
    )

    m4.metric(
        "Transactions",
        len(monthly_df)
    )

    st.caption(
        "Income and budget use the current "
        "sidebar settings."
    )

    # Prepare summary data
    summary_df = pd.DataFrame({
        "Metric": [
            "Monthly Income",
            "Monthly Budget",
            "Total Expenses",
            "Remaining Balance",
            "Remaining Budget"
        ],
        "Amount (INR)": [
            income,
            budget,
            total_expenses,
            balance,
            budget_remaining
        ]
    })

    # Category-wise report
    category_df = (
        monthly_df.groupby("Category")["Amount"]
        .sum()
        .reset_index()
        .sort_values("Amount", ascending=False)
    )

    st.divider()

    st.subheader("Financial Summary")

    st.dataframe(
        summary_df,
        hide_index=True
    )

    st.subheader("Category-wise Expenses")

    st.dataframe(
        category_df,
        hide_index=True
    )

    st.subheader("Transaction Preview")

    preview_df = monthly_df.copy()

    preview_df["Date"] = (
        preview_df["Date"]
        .dt.strftime("%Y-%m-%d")
    )

    st.dataframe(
        preview_df,
        hide_index=True
    )

    # File name
    file_name = (
        f"SpendSmart_Report_"
        f"{selected_year}_{selected_month:02d}"
    )

    # Download section
    st.divider()

    st.subheader("Download Financial Reports")

    download1, download2, download3 = st.columns(3)

    with download1:

        st.write("CSV Report")

        st.download_button(
            label="Download CSV",
            data=generate_csv(monthly_df),
            file_name=f"{file_name}.csv",
            mime="text/csv"
        )

    with download2:

        st.write("Excel Report")

        st.download_button(
            label="Download Excel",
            data=generate_excel(
                monthly_df,
                summary_df,
                category_df
            ),
            file_name=f"{file_name}.xlsx",
            mime=(
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            )
        )

    with download3:

        st.write("PDF Report")

        st.download_button(
            label="Download PDF",
            data=generate_pdf(
                monthly_df,
                summary_df,
                category_df,
                month_name,
                selected_year
            ),
            file_name=f"{file_name}.pdf",
            mime="application/pdf"
        )

    st.success(
        "Your financial reports are ready "
        "for download."
    )