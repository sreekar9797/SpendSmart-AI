import streamlit as st
import pandas as pd
import plotly.express as px
import calendar

from datetime import date


def show_dashboard(df, income, budget):

    st.header("📊 Financial Analytics Dashboard")

    st.caption(
        "Monitor your expenses, budget and spending habits."
    )

    today = date.today()

    df = df.copy()

    df["Date"] = pd.to_datetime(df["Date"])

    # =====================================
    # MONTH AND YEAR FILTER
    # =====================================

    years = sorted(
        set(df["Date"].dt.year.dropna().astype(int))
        | {today.year},
        reverse=True
    )

    filter1, filter2 = st.columns(2)

    with filter1:

        selected_month = st.selectbox(
            "Select Month",
            list(range(1, 13)),
            index=today.month - 1,
            format_func=lambda x: calendar.month_name[x]
        )

    with filter2:

        selected_year = st.selectbox(
            "Select Year",
            years,
            index=years.index(today.year)
        )

    monthly_df = df[
        (df["Date"].dt.month == selected_month)
        &
        (df["Date"].dt.year == selected_year)
    ].copy()

    st.caption(
        "Income and budget use your current sidebar settings."
    )

    # =====================================
    # FINANCIAL CALCULATIONS
    # =====================================

    total_expenses = float(
        monthly_df["Amount"].sum()
    )

    balance = income - total_expenses

    budget_remaining = budget - total_expenses

    budget_used = (
        total_expenses / budget * 100
        if budget > 0 else 0
    )

    total_transactions = len(monthly_df)

    # =====================================
    # FINANCIAL SUMMARY CARDS
    # =====================================

    st.subheader("Financial Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Monthly Income",
        f"₹{income:,.2f}"
    )

    col2.metric(
        "Total Expenses",
        f"₹{total_expenses:,.2f}"
    )

    col3.metric(
        "Remaining Balance",
        f"₹{balance:,.2f}"
    )

    col4.metric(
        "Budget Utilization",
        f"{budget_used:.1f}%"
    )

    st.divider()

    # =====================================
    # BUDGET STATUS
    # =====================================

    st.subheader("Monthly Budget Status")

    st.progress(
        min(max(budget_used / 100, 0.0), 1.0)
    )

    st.write(
        f"₹{total_expenses:,.2f} spent "
        f"out of ₹{budget:,.2f}"
    )

    if total_expenses > budget:

        st.error(
            f"Budget exceeded by "
            f"₹{abs(budget_remaining):,.2f}"
        )

    elif budget_used >= 80:

        st.warning(
            "You have used at least 80% "
            "of your monthly budget."
        )

    else:

        st.success(
            f"Remaining budget: "
            f"₹{budget_remaining:,.2f}"
        )

    # =====================================
    # CHECK AVAILABLE DATA
    # =====================================

    if monthly_df.empty:

        st.info(
            "No transactions found for the selected month. "
            "Add expenses to view analytics."
        )

    else:

        # =====================================
        # CATEGORY-WISE ANALYSIS
        # =====================================

        category_df = (
            monthly_df.groupby("Category")["Amount"]
            .sum()
            .reset_index()
            .sort_values("Amount", ascending=False)
        )

        chart1, chart2 = st.columns(2)

        with chart1:

            st.subheader("Expense Distribution")

            pie_chart = px.pie(
                category_df,
                names="Category",
                values="Amount",
                hole=0.5
            )

            pie_chart.update_traces(
                textposition="inside",
                textinfo="percent"
            )

            pie_chart.update_layout(
                margin=dict(l=10, r=10, t=20, b=10)
            )

            st.plotly_chart(
                pie_chart,
                use_container_width=True
            )

        with chart2:

            st.subheader("Category-wise Expenses")

            bar_chart = px.bar(
                category_df,
                x="Category",
                y="Amount",
                color="Category",
                text_auto=".2s"
            )

            bar_chart.update_layout(
                showlegend=False,
                xaxis_title="Category",
                yaxis_title="Amount (₹)",
                margin=dict(l=10, r=10, t=20, b=10)
            )

            st.plotly_chart(
                bar_chart,
                use_container_width=True
            )

        # =====================================
        # DAILY SPENDING TREND
        # =====================================

        st.subheader("Daily Spending Trend")

        daily_df = (
            monthly_df.groupby("Date")["Amount"]
            .sum()
            .reset_index()
            .sort_values("Date")
        )

        line_chart = px.line(
            daily_df,
            x="Date",
            y="Amount",
            markers=True
        )

        line_chart.update_layout(
            xaxis_title="Transaction Date",
            yaxis_title="Daily Expenses (₹)"
        )

        st.plotly_chart(
            line_chart,
            use_container_width=True
        )

        # =====================================
        # SMART FINANCIAL INSIGHTS
        # =====================================

        st.subheader("💡 Smart Financial Insights")

        highest_category = (
            category_df.iloc[0]["Category"]
        )

        highest_amount = float(
            category_df.iloc[0]["Amount"]
        )

        highest_percentage = (
            highest_amount / total_expenses * 100
            if total_expenses > 0 else 0
        )

        average_transaction = (
            total_expenses / total_transactions
        )

        highest_transaction = float(
            monthly_df["Amount"].max()
        )

        insight1, insight2, insight3 = st.columns(3)

        insight1.metric(
            "Total Transactions",
            total_transactions
        )

        insight2.metric(
            "Average Transaction",
            f"₹{average_transaction:,.2f}"
        )

        insight3.metric(
            "Highest Transaction",
            f"₹{highest_transaction:,.2f}"
        )

        st.info(
            f"Your highest spending category is "
            f"{highest_category}, accounting for "
            f"{highest_percentage:.1f}% "
            f"of your total expenses."
        )

        if balance < 0:

            st.warning(
                "Your expenses are greater than "
                "your configured monthly income."
            )

        else:

            st.success(
                f"Your remaining balance is "
                f"₹{balance:,.2f}."
            )

        # =====================================
        # RECENT TRANSACTIONS
        # =====================================

        st.subheader("Recent Transactions")

        recent_df = monthly_df.sort_values(
            ["Date", "ID"],
            ascending=False
        ).head(5).copy()

        recent_df["Date"] = (
            recent_df["Date"].dt.strftime("%Y-%m-%d")
        )

        st.dataframe(
            recent_df[
                ["Date", "Description", "Category", "Amount"]
            ],
            hide_index=True,
            use_container_width=True
        )

    # =====================================
    # MONTHLY SPENDING COMPARISON
    # =====================================

    st.divider()

    st.subheader("Monthly Spending Comparison")

    if not df.empty:

        history_df = df.copy()

        history_df["Month"] = (
            history_df["Date"]
            .dt.to_period("M")
            .astype(str)
        )

        monthly_history = (
            history_df.groupby("Month")["Amount"]
            .sum()
            .reset_index()
            .sort_values("Month")
        )

        monthly_chart = px.bar(
            monthly_history,
            x="Month",
            y="Amount",
            text_auto=".2s"
        )

        monthly_chart.update_layout(
            xaxis_title="Month",
            yaxis_title="Total Expenses (₹)"
        )

        st.plotly_chart(
            monthly_chart,
            use_container_width=True
        )

    else:

        st.info(
            "Add transactions to view monthly comparisons."
        )