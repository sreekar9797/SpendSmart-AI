import streamlit as st
import pandas as pd
from datetime import date

from database.db import (
    create_table,
    add_expense,
    get_expenses,
    update_expense,
    delete_expense
)

from models.predict import predict_category
from components.dashboard import show_dashboard
from components.reports import show_reports
from models.forecast import (
    get_historical_expenses,
    predict_future_expenses
)

# Website configuration
st.set_page_config(
    page_title="SpendSmart AI",
    page_icon="💰",
    layout="wide"
)

# Initialize database
create_table()

# Expense categories
categories = [
    "Food",
    "Travel",
    "Shopping",
    "Rent",
    "Bills",
    "Education",
    "Healthcare",
    "Entertainment",
    "Others"
]

# Website heading
st.title("💰 SpendSmart AI")

st.caption(
    "AI-Powered Personal Finance Management"
)

# Sidebar navigation
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go to",
    [
        "Dashboard",
        "Add Expense",
        "Transactions",
        "Manage Expenses",
        "AI Classifier",
        "Expense Forecast",
        "Reports"
    ]
)

# Financial settings
st.sidebar.header("Financial Settings")

income = st.sidebar.number_input(
    "Monthly Income (₹)",
    min_value=0,
    value=25000,
    step=500
)

budget = st.sidebar.number_input(
    "Monthly Budget (₹)",
    min_value=1,
    value=20000,
    step=500
)

# Load database records
df = pd.DataFrame(
    get_expenses(),
    columns=[
        "ID",
        "Date",
        "Description",
        "Category",
        "Amount"
    ]
)

df["Date"] = pd.to_datetime(df["Date"])

# Display success messages
if "message" in st.session_state:

    st.success(
        st.session_state.pop("message")
    )


# =====================================
# PAGE 1: DASHBOARD
# =====================================

if page == "Dashboard":
    show_dashboard(df, income, budget)


# =====================================
# PAGE 2: ADD EXPENSE WITH AI
# =====================================

elif page == "Add Expense":

    st.header("Add Daily Expense")

    expense_date = st.date_input(
        "Transaction Date",
        value=date.today(),
        max_value=date.today()
    )

    description = st.text_input(
        "Expense Description",
        placeholder="Example: Petrol for bike"
    )

    # Initialize AI category
    if "ai_category" not in st.session_state:

        st.session_state.ai_category = "Others"

    # AI prediction button
    if st.button("🤖 Predict Category"):

        if description.strip():

            try:

                prediction, confidence = (
                    predict_category(description)
                )

                st.session_state.ai_category = (
                    prediction
                )

                st.success(
                    f"AI Suggested Category: {prediction}"
                )

                st.caption(
                    f"Model Confidence: {confidence:.2f}%"
                )

            except Exception as error:

                st.error(
                    f"Prediction failed: {error}"
                )

        else:

            st.warning(
                "Please enter an expense description."
            )

    # User can change predicted category
    category = st.selectbox(
        "Expense Category",
        categories,
        key="ai_category"
    )

    amount = st.number_input(
        "Expense Amount (₹)",
        min_value=0.0,
        step=10.0
    )

    if st.button("Save Expense"):

        if description.strip() and amount > 0:

            add_expense(
                expense_date.isoformat(),
                description.strip(),
                category,
                amount
            )

            st.session_state.message = (
                "Expense saved successfully!"
            )

            st.rerun()

        else:

            st.error(
                "Enter a description and valid amount."
            )


# =====================================
# PAGE 3: TRANSACTIONS
# =====================================

elif page == "Transactions":

    st.header("Transaction History")

    search = st.text_input(
        "Search Expenses"
    )

    selected_category = st.selectbox(
        "Filter by Category",
        ["All"] + categories
    )

    filtered_df = df.copy()

    if search.strip():

        filtered_df = filtered_df[
            filtered_df["Description"].str.contains(
                search.strip(),
                case=False,
                regex=False,
                na=False
            )
        ]

    if selected_category != "All":

        filtered_df = filtered_df[
            filtered_df["Category"]
            == selected_category
        ]

    if not filtered_df.empty:

        display_df = filtered_df.copy()

        display_df["Date"] = (
            display_df["Date"].dt.strftime(
                "%Y-%m-%d"
            )
        )

        st.dataframe(
            display_df,
            hide_index=True
        )

        st.metric(
            "Filtered Total",
            f"₹{filtered_df['Amount'].sum():,.2f}"
        )

        st.write(
            f"Transactions found: {len(filtered_df)}"
        )

    else:

        st.info("No matching expenses found.")


# =====================================
# PAGE 4: MANAGE EXPENSES
# =====================================

elif page == "Manage Expenses":

    st.header("Edit or Delete Expenses")

    if df.empty:

        st.info("No expenses available.")

    else:

        expense_options = {
            int(row["ID"]):
            f"ID {row['ID']} - "
            f"{row['Description']} - "
            f"₹{row['Amount']:,.2f}"
            for _, row in df.iterrows()
        }

        selected_id = st.selectbox(
            "Select Expense",
            list(expense_options.keys()),
            format_func=lambda x: expense_options[x]
        )

        selected_expense = df[
            df["ID"] == selected_id
        ].iloc[0]

        action = st.radio(
            "Choose Action",
            ["Edit Expense", "Delete Expense"]
        )

        if action == "Edit Expense":

            with st.form(f"edit_{selected_id}"):

                new_date = st.date_input(
                    "Transaction Date",
                    value=selected_expense["Date"].date(),
                    max_value=date.today()
                )

                new_description = st.text_input(
                    "Description",
                    value=selected_expense["Description"]
                )

                old_category = selected_expense["Category"]

                category_index = (
                    categories.index(old_category)
                    if old_category in categories
                    else categories.index("Others")
                )

                new_category = st.selectbox(
                    "Category",
                    categories,
                    index=category_index
                )

                new_amount = st.number_input(
                    "Amount (₹)",
                    min_value=0.0,
                    value=float(
                        selected_expense["Amount"]
                    ),
                    step=10.0
                )

                updated = st.form_submit_button(
                    "Update Expense"
                )

                if updated:

                    if (
                        new_description.strip()
                        and new_amount > 0
                    ):

                        success = update_expense(
                            selected_id,
                            new_date.isoformat(),
                            new_description.strip(),
                            new_category,
                            new_amount
                        )

                        if success:

                            st.session_state.message = (
                                "Expense updated successfully!"
                            )

                            st.rerun()

                        else:

                            st.error("Expense not found.")

                    else:

                        st.error("Enter valid details.")

        else:

            st.warning(
                "Deleting an expense is permanent."
            )

            confirm = st.checkbox(
                "Confirm deletion",
                key=f"delete_{selected_id}"
            )

            if st.button(
                "Delete Expense",
                disabled=not confirm
            ):

                success = delete_expense(selected_id)

                if success:

                    st.session_state.message = (
                        "Expense deleted successfully!"
                    )

                    st.rerun()

                else:

                    st.error("Expense not found.")


# =====================================
# PAGE 5: AI CLASSIFIER
# =====================================

elif page == "AI Classifier":

    st.header("🤖 AI Expense Classifier")

    st.write(
        "Enter an expense description to predict "
        "its category using Machine Learning."
    )

    text = st.text_input(
        "Enter Expense Description",
        placeholder="Example: Chicken biryani"
    )

    if st.button("Predict Expense Category"):

        if text.strip():

            try:

                prediction, confidence = (
                    predict_category(text)
                )

                col1, col2 = st.columns(2)

                col1.metric(
                    "Predicted Category",
                    prediction
                )

                col2.metric(
                    "Model Confidence",
                    f"{confidence:.2f}%"
                )

                st.progress(
                    min(confidence / 100, 1.0)
                )

                st.info(
                    "AI predictions may be incorrect. "
                    "Always verify the suggested category."
                )

            except Exception as error:

                st.error(
                    f"Prediction failed: {error}"
                )

        else:

            st.warning(
                "Please enter an expense description."
            )

    st.divider()

    st.subheader("About the AI Model")

    st.write("Algorithm: Multinomial Naive Bayes")

    st.write("Text Processing: TF-IDF")

    st.write("Training Dataset: 90 sample records")

    st.write("Supported Categories: 9")

    st.write("Learning Type: Supervised Learning")

# =====================================
# PAGE 6: EXPENSE FORECAST
# =====================================

elif page == "Expense Forecast":

    st.header("📈 Future Expense Prediction")

    st.write(
        "Predict future monthly expenses "
        "using Linear Regression."
    )

    st.info(
        "Demo mode: Predictions are based on "
        "12 synthetic monthly expense records, "
        "not your personal transactions."
    )

    try:

        historical_df = get_historical_expenses()

        st.subheader("Historical Monthly Expenses")

        st.line_chart(
            historical_df.set_index("month")[
                "total_expenses"
            ]
        )

        st.subheader("Forecast Settings")

        months = st.slider(
            "Number of months to predict",
            min_value=1,
            max_value=6,
            value=3
        )

        forecast_df = predict_future_expenses(
            months
        )

        next_month = forecast_df.iloc[0]

        predicted_amount = float(
            next_month["predicted_expenses"]
        )

        previous_expense = float(
            historical_df[
                "total_expenses"
            ].iloc[-1]
        )

        estimated_savings = (
            income - predicted_amount
        )

        budget_remaining = (
            budget - predicted_amount
        )

        st.subheader(
            f"Forecast for {next_month['month']}"
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Previous Month Expenses",
            f"₹{previous_expense:,.2f}"
        )

        col2.metric(
            "Predicted Monthly Expenses",
            f"₹{predicted_amount:,.2f}"
        )

        col3, col4 = st.columns(2)

        col3.metric(
            "Monthly Budget",
            f"₹{budget:,.2f}"
        )

        col4.metric(
            "Estimated Savings from Income",
            f"₹{estimated_savings:,.2f}"
        )

        # Budget prediction alerts
        st.subheader("AI Budget Alert")

        if predicted_amount > budget:

            st.error(
                f"Predicted expenses may exceed "
                f"your budget by "
                f"₹{abs(budget_remaining):,.2f}."
            )

        elif predicted_amount >= budget * 0.8:

            st.warning(
                "Predicted expenses are approaching "
                "your monthly budget limit."
            )

        else:

            st.success(
                "Predicted expenses are within "
                "your monthly budget."
            )

        # Historical and future expense chart
        st.subheader("Historical vs Predicted Expenses")

        history_chart = historical_df.rename(
            columns={
                "total_expenses": "Historical"
            }
        ).set_index("month")

        forecast_chart = forecast_df.rename(
            columns={
                "predicted_expenses": "Predicted"
            }
        ).set_index("month")

        chart_df = pd.concat(
            [history_chart, forecast_chart],
            axis=0
        ).sort_index()

        # Connect forecast line to latest actual value
        last_month = historical_df["month"].iloc[-1]

        chart_df.loc[
            last_month, "Predicted"
        ] = previous_expense

        st.line_chart(
            chart_df[["Historical", "Predicted"]]
        )

        # Display future predictions
        st.subheader("Future Monthly Predictions")

        display_forecast = forecast_df.copy()

        display_forecast["budget_remaining"] = (
            budget
            - display_forecast["predicted_expenses"]
        )

        display_forecast["estimated_savings"] = (
            income
            - display_forecast["predicted_expenses"]
        )

        st.dataframe(
            display_forecast,
            hide_index=True
        )

        st.subheader("About the Forecast Model")

        st.write("Algorithm: Linear Regression")

        st.write("Learning Type: Supervised Learning")

        st.write("Dataset: 12 sample monthly records")

        st.write("Forecast Range: 1 to 6 months")

        st.caption(
            "Forecasts are estimates, not guaranteed "
            "future expenses."
        )

    except Exception as error:

        st.error(
            f"Forecast could not be generated: {error}"
        )

        st.info(
            "Check monthly_expenses.csv and "
            "expense_forecast.pkl."
        )


# =====================================
# PAGE 7: FINANCIAL REPORTS
# =====================================

elif page == "Reports":

    show_reports(df, income, budget)


# Footer
st.divider()

st.caption(
    "SpendSmart AI | Version 7.0 | "
    "AI-Powered Personal Finance Management"
)