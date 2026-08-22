import streamlit as st
import pandas as pd
import sqlite3

st.set_page_config(page_title="Expense Tracker - SQL Analytics", page_icon="📊", layout="wide")

st.title("📊 Expense Tracker & SQL Query Analytics")
st.write("An interactive Streamlit app demonstrating SQL analysis on personal expense data.")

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
    cursor.execute("SELECT COUNT(*) FROM expenses")
    if cursor.fetchone()[0] == 0:
        sample_data = [
            ('2026-08-01', 'Food', 250.0, 'Lunch at restaurant'),
            ('2026-08-02', 'Transport', 500.0, 'Fuel refill'),
            ('2026-08-03', 'Shopping', 1500.0, 'New clothes'),
            ('2026-08-04', 'Bills', 2200.0, 'Electricity bill'),
            ('2026-08-05', 'Food', 180.0, 'Snacks'),
            ('2026-08-06', 'Entertainment', 450.0, 'Movie ticket'),
            ('2026-08-07', 'Shopping', 3200.0, 'Headphones'),
            ('2026-08-08', 'Bills', 800.0, 'Wifi bill'),
            ('2026-08-09', 'Food', 600.0, 'Dinner with friends'),
            ('2026-08-10', 'Transport', 120.0, 'Cab fare')
        ]
        cursor.executemany("INSERT INTO expenses (Date, Category, Amount, Description) VALUES (?, ?, ?, ?)", sample_data)
        conn.commit()
    conn.close()

init_db()

st.sidebar.header("➕ Add New Expense")
date = st.sidebar.date_input("Date")
category = st.sidebar.selectbox("Category", ['Food', 'Transport', 'Shopping', 'Bills', 'Entertainment', 'Other'])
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
        st.sidebar.success("Expense Saved to SQL Database!")
        st.rerun()
    else:
        st.sidebar.warning("Please enter a valid amount.")

tab1, tab2, tab3 = st.tabs(["📋 All Records & Summary", "🔍 15 Standard SQL Queries", "🎯 10 Self-Created SQL Queries"])

with tab1:
    st.subheader("Data Overview")
    conn = get_connection()
    df_all = pd.read_sql_query("SELECT * FROM expenses", conn)
    conn.close()
    
    col1, col2 = st.columns(2)
    col1.metric("Total Expenses Count", len(df_all))
    col2.metric("Total Amount Spent", f"₹ {df_all['Amount'].sum():.2f}" if not df_all.empty else "₹ 0.00")
    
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
        "Query 10: Expenses Sorted by Amount (High to Low)": "SELECT * FROM expenses ORDER BY Amount DESC;",
        "Query 11: Expenses Sorted by Date (Latest First)": "SELECT * FROM expenses ORDER BY Date DESC;",
        "Query 12: Unique Categories": "SELECT DISTINCT Category FROM expenses;",
        "Query 13: Category Count": "SELECT Category, COUNT(*) AS Count FROM expenses GROUP BY Category;",
        "Query 14: Transport & Bills Expenses": "SELECT * FROM expenses WHERE Category IN ('Transport', 'Bills');",
        "Query 15: Expenses with Description": "SELECT * FROM expenses WHERE Description != '';"
    }
    
    selected_q15 = st.selectbox("Select Question to View SQL & Result:", list(queries_15.keys()))
    sql_code_15 = queries_15[selected_q15]
    st.code(sql_code_15, language='sql')
    
    conn = get_connection()
    res_df_15 = pd.read_sql_query(sql_code_15, conn)
    conn.close()
    st.dataframe(res_df_15, use_container_width=True)

with tab3:
    st.subheader("10 Additional Self-Created SQL Queries")
    queries_10 = {
        "Custom Q1: Total expenditure across all categories": "SELECT SUM(Amount) AS Total_Spent FROM expenses;",
        "Custom Q2: Category-wise total spending in descending order": "SELECT Category, SUM(Amount) AS Total FROM expenses GROUP BY Category ORDER BY Total DESC;",
        "Custom Q3: Top 5 most expensive single transactions": "SELECT * FROM expenses ORDER BY Amount DESC LIMIT 5;",
        "Custom Q4: Average spending per transaction": "SELECT AVG(Amount) AS Avg_Expense FROM expenses;",
        "Custom Q5: Total number of transactions per category": "SELECT Category, COUNT(*) AS Transaction_Count FROM expenses GROUP BY Category;",
        "Custom Q6: Expenses where amount spent is greater than ₹1,000": "SELECT * FROM expenses WHERE Amount > 1000;",
        "Custom Q7: Total spending on 'Food' category": "SELECT SUM(Amount) AS Food_Spent FROM expenses WHERE Category = 'Food';",
        "Custom Q8: Minimum and Maximum single expense recorded": "SELECT MIN(Amount) AS Min_Expense, MAX(Amount) AS Max_Expense FROM expenses;",
        "Custom Q9: List expenses containing notes or descriptions": "SELECT * FROM expenses WHERE Description IS NOT NULL AND Description != '';",
        "Custom Q10: Monthly total expenditure summary": "SELECT strftime('%Y-%m', Date) AS Month, SUM(Amount) AS Monthly_Total FROM expenses GROUP BY Month;"
    }
    
    selected_q10 = st.selectbox("Select Your Custom SQL Question:", list(queries_10.keys()))
    sql_code_10 = queries_10[selected_q10]
    st.code(sql_code_10, language='sql')
    
    conn = get_connection()
    res_df_10 = pd.read_sql_query(sql_code_10, conn)
    conn.close()
    st.dataframe(res_df_10, use_container_width=True)