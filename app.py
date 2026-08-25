import streamlit as st
import pandas as pd
import sqlite3
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()

st.set_page_config(page_title="Expense Tracker - SQL Analytics", page_icon="📊", layout="wide")

st.title("📊 Expense Tracker & SQL Query Analytics")
st.write("Interactive Streamlit app demonstrating SQL analysis with automated Faker dummy data.")

DB_FILE = 'expenses_db.db'

def get_connection():
    return sqlite3.connect(DB_FILE)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Date TEXT,
            Category TEXT,
            Amount REAL,
            Description TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- SIDEBAR: Add Single Expense & Faker Generator ---
st.sidebar.header("➕ Add Expense")
date = st.sidebar.date_input("Date")
category = st.sidebar.selectbox("Category", ['Food', 'Transport', 'Shopping', 'Bills', 'Entertainment', 'Healthcare', 'Other'])
amount = st.sidebar.number_input("Amount (₹)", min_value=0.0, format="%.2f")
description = st.sidebar.text_input("Description")

if st.sidebar.button("Save Expense"):
    if amount > 0:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO expenses (Date, Category, Amount, Description) VALUES (?, ?, ?, ?)",
                       (str(date), category, amount, description))
        conn.commit()
        conn.close()
        st.sidebar.success("Expense Saved!")
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.header("🎲 Generate Dummy Data (Faker)")
if st.sidebar.button("Generate 100 Expenses (Jan-Dec 2026)"):
    conn = get_connection()
    cursor = conn.cursor()
    categories = ['Food', 'Transport', 'Shopping', 'Bills', 'Entertainment', 'Healthcare']
    
    # Generate 100 fake expenses spread from Jan 1, 2026 to Dec 31, 2026
    start_date = datetime(2026, 1, 1)
    for _ in range(100):
        random_days = random.randint(0, 364)
        exp_date = (start_date + timedelta(days=random_days)).strftime('%Y-%m-%d')
        exp_cat = random.choice(categories)
        exp_amt = round(random.uniform(100.0, 5000.0), 2)
        exp_desc = fake.sentence(nb_words=3)
        cursor.execute("INSERT INTO expenses (Date, Category, Amount, Description) VALUES (?, ?, ?, ?)",
                       (exp_date, exp_cat, exp_amt, exp_desc))
    conn.commit()
    conn.close()
    st.sidebar.success("100 Dummy Expenses Generated Successfully!")
    st.rerun()

# --- MAIN TABS ---
tab1, tab2, tab3 = st.tabs(["📋 Summary & Monthly Totals", "🔍 Mandatory SQL Queries", "🎯 Custom SQL Queries"])

with tab1:
    st.subheader("Data Overview & Monthly Spending (Jan - Dec)")
    conn = get_connection()
    df_all = pd.read_sql_query("SELECT * FROM expenses ORDER BY Date ASC", conn)
    
    col1, col2 = st.columns(2)
    col1.metric("Total Expenses Count", len(df_all))
    col2.metric("Total Amount Spent", f"₹ {df_all['Amount'].sum():.2f}" if not df_all.empty else "₹ 0.00")
    
    st.markdown("### 📅 Monthly Total Amount Spent (Jan to Dec)")
    monthly_query = """
        SELECT strftime('%Y-%m', Date) AS Month, 
               COUNT(*) AS Total_Transactions, 
               ROUND(SUM(Amount), 2) AS Total_Monthly_Amount 
        FROM expenses 
        GROUP BY Month 
        ORDER BY Month ASC;
    """
    df_monthly = pd.read_sql_query(monthly_query, conn)
    conn.close()
    
    st.dataframe(df_monthly, use_container_width=True)
    
    st.markdown("### All Records Table")
    st.dataframe(df_all, use_container_width=True)

with tab2:
    st.subheader("15 Mandatory SQL Queries")
    queries_15 = {
        "Query 1: Select All Expenses": "SELECT * FROM expenses;",
        "Query 2: Total Spent": "SELECT SUM(Amount) AS Total_Spent FROM expenses;",
        "Query 3: Count Total Transactions": "SELECT COUNT(*) AS Total_Transactions FROM expenses;",
        "Query 4: Category-wise Spending": "SELECT Category, SUM(Amount) AS Total FROM expenses GROUP BY Category;",
        "Query 5: Expenses > ₹500": "SELECT * FROM expenses WHERE Amount > 500;",
        "Query 6: Average Expense": "SELECT AVG(Amount) AS Average_Spent FROM expenses;",
        "Query 7: Food Expenses Only": "SELECT * FROM expenses WHERE Category = 'Food';",
        "Query 8: Highest Expense": "SELECT MAX(Amount) AS Max_Expense FROM expenses;",
        "Query 9: Lowest Expense": "SELECT MIN(Amount) AS Min_Expense FROM expenses;",
        "Query 10: Expenses Sorted by Amount": "SELECT * FROM expenses ORDER BY Amount DESC;",
        "Query 11: Expenses Sorted by Date": "SELECT * FROM expenses ORDER BY Date DESC;",
        "Query 12: Unique Categories": "SELECT DISTINCT Category FROM expenses;",
        "Query 13: Category Count": "SELECT Category, COUNT(*) AS Count FROM expenses GROUP BY Category;",
        "Query 14: Transport & Bills": "SELECT * FROM expenses WHERE Category IN ('Transport', 'Bills');",
        "Query 15: Expenses with Description": "SELECT * FROM expenses WHERE Description != '';"
    }
    
    selected_q15 = st.selectbox("Select Question:", list(queries_15.keys()))
    st.code(queries_15[selected_q15], language='sql')
    conn = get_connection()
    st.dataframe(pd.read_sql_query(queries_15[selected_q15], conn), use_container_width=True)
    conn.close()

with tab3:
    st.subheader("10 Custom SQL Queries")
    queries_10 = {
        "Custom Q1: Monthly Summary (Jan to Dec Total)": "SELECT strftime('%Y-%m', Date) AS Month, SUM(Amount) AS Total FROM expenses GROUP BY Month ORDER BY Month;",
        "Custom Q2: Category-wise Total": "SELECT Category, SUM(Amount) AS Total FROM expenses GROUP BY Category ORDER BY Total DESC;",
        "Custom Q3: Top 5 Expensive Transactions": "SELECT * FROM expenses ORDER BY Amount DESC LIMIT 5;",
        "Custom Q4: Average Spending": "SELECT AVG(Amount) AS Avg_Expense FROM expenses;",
        "Custom Q5: Transactions Per Category": "SELECT Category, COUNT(*) FROM expenses GROUP BY Category;",
        "Custom Q6: Expenses Greater Than ₹1000": "SELECT * FROM expenses WHERE Amount > 1000;",
        "Custom Q7: Total Food Spending": "SELECT SUM(Amount) FROM expenses WHERE Category = 'Food';",
        "Custom Q8: Min and Max Expense": "SELECT MIN(Amount), MAX(Amount) FROM expenses;",
        "Custom Q9: Non-empty Descriptions": "SELECT * FROM expenses WHERE Description != '';",
        "Custom Q10: Total Expenditure": "SELECT SUM(Amount) AS Grand_Total FROM expenses;"
    }
    
    selected_q10 = st.selectbox("Select Custom Question:", list(queries_10.keys()))
    st.code(queries_10[selected_q10], language='sql')
    conn = get_connection()
    st.dataframe(pd.read_sql_query(queries_10[selected_q10], conn), use_container_width=True)
    conn.close()
