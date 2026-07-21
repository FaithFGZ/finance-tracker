
import streamlit as st
import pandas as pd
from datetime import date
import json
from pathlib import Path
from io import BytesIO

DATA_FILE = "finance_data.json"

st.set_page_config(page_title="PHP Finance Tracker", layout="centered")

# Change these before publishing
APP_USERNAME = "admin"
APP_PASSWORD = "1234"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("🔐 Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == APP_USERNAME and password == APP_PASSWORD:
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Invalid username or password")

    st.stop()

def load_data():
    if Path(DATA_FILE).exists():
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"goal": 100000, "transactions": []}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

data = load_data()

st.title("🇵🇭 Personal Finance Tracker")

with st.sidebar:
    st.header("Settings")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    goal = st.number_input(
        "Savings Goal (₱)",
        min_value=0.0,
        value=float(data.get("goal", 100000))
    )

    data["goal"] = goal
    save_data(data)

st.subheader("➕ Add Transaction")

trans_date = st.date_input("Date", value=date.today())

col1, col2 = st.columns(2)

with col1:
    trans_type = st.selectbox("Type", ["Income", "Expense"])

with col2:
    amount = st.number_input("Amount (₱)", min_value=0.0, step=100.0)

category = st.selectbox(
    "Category",
    ["Food", "Bills", "Rent", "Transport",
     "Shopping", "Entertainment",
     "Salary", "Business", "Other"]
)

description = st.text_input("Description")

if st.button("Save Transaction", use_container_width=True):
    data["transactions"].append({
        "date": str(trans_date),
        "type": trans_type,
        "amount": amount if trans_type == "Income" else -amount,
        "category": category,
        "description": description
    })
    save_data(data)
    st.success("Transaction saved")
    st.rerun()

df = pd.DataFrame(data["transactions"])

if not df.empty:

    balance = df["amount"].sum()
    income = df[df["amount"] > 0]["amount"].sum()
    expenses = abs(df[df["amount"] < 0]["amount"].sum())

    st.subheader("📊 Dashboard")

    c1, c2, c3 = st.columns(3)

    c1.metric("Balance", f"₱{balance:,.2f}")
    c2.metric("Income", f"₱{income:,.2f}")
    c3.metric("Expenses", f"₱{expenses:,.2f}")

    progress = (balance / goal * 100) if goal else 0

    st.progress(min(progress / 100, 1.0))
    st.caption(f"Savings Goal Progress: {progress:.1f}%")

    st.subheader("📋 Transaction History")

    display_df = df.copy()
    display_df.insert(0, "ID", range(1, len(display_df) + 1))

    st.dataframe(display_df, use_container_width=True)

    st.subheader("🗑 Delete Transaction")

    options = [
        f"{i+1} | {t['date']} | {t['category']} | ₱{abs(t['amount']):,.2f}"
        for i, t in enumerate(data["transactions"])
    ]

    selected = st.selectbox("Choose transaction", options)

    if st.button("Delete Selected", use_container_width=True):
        idx = int(selected.split("|")[0].strip()) - 1
        del data["transactions"][idx]
        save_data(data)
        st.success("Transaction deleted")
        st.rerun()

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        display_df.to_excel(
            writer,
            sheet_name="Transactions",
            index=False
        )

    st.download_button(
        "📥 Download Excel Report",
        output.getvalue(),
        "finance_report.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

else:
    st.info("No transactions yet.")
