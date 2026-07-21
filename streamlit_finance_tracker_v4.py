import streamlit as st
import pandas as pd
from datetime import date
from io import BytesIO
from supabase import create_client

# ==========================
# CONFIG
# ==========================

APP_USERNAME = "admin"
APP_PASSWORD = "1234"

SUPABASE_URL = st.secrets["https://fkeqcccoozschsjhtste.supabase.co/rest/v1/"]
SUPABASE_KEY = st.secrets["sb_publishable_Qiu8O6sxoC_vN6FSh4jTfA_BuqWLYDX"]

# ==========================
# PAGE
# ==========================

st.set_page_config(
    page_title="PHP Finance Tracker",
    layout="centered"
)

# ==========================
# LOGIN
# ==========================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    st.title("🔐 Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        if (
            username == APP_USERNAME
            and password == APP_PASSWORD
        ):
            st.session_state.logged_in = True
            st.rerun()

        else:
            st.error("Invalid username or password")

    st.stop()

# ==========================
# SUPABASE
# ==========================

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)

# ==========================
# HEADER
# ==========================

st.title("🇵🇭 Personal Finance Tracker")

if st.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

# ==========================
# ADD TRANSACTION
# ==========================

st.subheader("➕ Add Transaction")

trans_date = st.date_input(
    "Date",
    value=date.today()
)

col1, col2 = st.columns(2)

with col1:
    trans_type = st.selectbox(
        "Type",
        ["Income", "Expense"]
    )

with col2:
    amount = st.number_input(
        "Amount (₱)",
        min_value=0.0,
        step=100.0
    )

category = st.selectbox(
    "Category",
    [
        "Food",
        "Bills",
        "Rent",
        "Transport",
        "Shopping",
        "Entertainment",
        "Salary",
        "Business",
        "Other"
    ]
)

description = st.text_input("Description")

if st.button("Save Transaction"):

    final_amount = amount

    if trans_type == "Expense":
        final_amount = -amount

    try:

        supabase.table(
            "transactions"
        ).insert({
            "date": str(trans_date),
            "type": trans_type,
            "amount": final_amount,
            "category": category,
            "description": description
        }).execute()

        st.success("Transaction saved")

        st.rerun()

    except Exception as e:
        st.error(str(e))

# ==========================
# LOAD TRANSACTIONS
# ==========================

try:

    result = (
        supabase
        .table("transactions")
        .select("*")
        .order("id")
        .execute()
    )

    rows = result.data

except Exception as e:

    st.error(e)

    rows = []

# ==========================
# DASHBOARD
# ==========================

if rows:

    df = pd.DataFrame(rows)

    balance = df["amount"].sum()

    income = (
        df[df["amount"] > 0]["amount"]
        .sum()
    )

    expenses = abs(
        df[df["amount"] < 0]["amount"]
        .sum()
    )

    st.subheader("📊 Dashboard")

    a, b, c = st.columns(3)

    a.metric(
        "Balance",
        f"₱{balance:,.2f}"
    )

    b.metric(
        "Income",
        f"₱{income:,.2f}"
    )

    c.metric(
        "Expenses",
        f"₱{expenses:,.2f}"
    )

    st.subheader("📋 Transactions")

    st.dataframe(
        df,
        use_container_width=True
    )

    # ==========================
    # DELETE
    # ==========================

    st.subheader("🗑 Delete Transaction")

    selected_id = st.selectbox(
        "Select ID",
        df["id"].tolist()
    )

    if st.button("Delete Selected"):

        try:

            (
                supabase
                .table("transactions")
                .delete()
                .eq("id", selected_id)
                .execute()
            )

            st.success(
                "Transaction deleted"
            )

            st.rerun()

        except Exception as e:

            st.error(str(e))

    # ==========================
    # EXCEL EXPORT
    # ==========================

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            index=False,
            sheet_name="Transactions"
        )

    st.download_button(
        "📥 Download Excel Report",
        output.getvalue(),
        "finance_report.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

else:

    st.info(
        "No transactions yet."
    )
