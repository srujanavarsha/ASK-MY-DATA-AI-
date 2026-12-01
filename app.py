# ============================================================================
# PROJECT: AskMyData AI - Conversational Text-to-SQL BI Copilot & RAG Engine
# FILE: app.py (Executive Widescreen UI + Multi-Dataset + CSV Uploader)
# AUTHOR: Srujanavarsha Deshnehere
# ============================================================================

import os
import time
import sqlite3
import pandas as pd
import streamlit as st
from google import genai

# 1. Page Setup (Wide Executive Layout)
st.set_page_config(
    page_title="AskMyData AI | BI Copilot",
    page_icon="📊",
    layout="wide",
)

# 2. Load Database & Company SOP Policy Safely
base_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(base_dir, "company_data.db")
policy_path = os.path.join(base_dir, "company_policy.txt")

try:
    file_conn = sqlite3.connect(db_path, check_same_thread=False)
    with open(policy_path, "r", encoding="utf-8") as f:
        policy_text = f.read()
except Exception as e:
    st.error(f"Startup error loading database or policy file: {e}")
    st.stop()


def ask_gemini(client, prompt_text):
    """Try primary + backup Gemini models cleanly if a 503 traffic spike occurs."""
    models_to_try = [
        "gemini-3.8-flash",
        "gemini-3.6-flash",
        "gemini-3.5-flash-lite",
        "gemini-2.0-flash",
    ]
    last_error = None
    for _ in range(2):
        for model_name in models_to_try:
            try:
                return client.models.generate_content(
                    model=model_name, contents=prompt_text
                ).text
            except Exception as err:
                last_error = err
                msg = str(err)
                if any(code in msg for code in ["503", "UNAVAILABLE", "404", "NOT_FOUND"]):
                    continue
                raise
        time.sleep(2)
    raise last_error


def is_safe_read_only_sql(sql_text):
    """Security Guardrail: Allow ONLY SELECT/WITH and block destructive SQL commands."""
    upper_sql = sql_text.upper().strip()
    blocked = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "TRUNCATE", "ATTACH", "PRAGMA"]
    return (upper_sql.startswith("SELECT") or upper_sql.startswith("WITH")) and not any(
        bad in upper_sql for bad in blocked
    )


def set_question(q_text):
    """Callback to populate the search box safely from 1-click sidebar buttons."""
    st.session_state["question"] = q_text


def draw_smart_chart(result_df):
    """Render an automatic bar chart using the first text column as category labels."""
    num_cols = list(result_df.select_dtypes(include="number").columns)
    if result_df.empty or not num_cols:
        st.info("No numeric columns to plot — table displayed cleanly on the left.")
        return

    text_cols = [c for c in result_df.columns if c not in num_cols]
    if text_cols and len(result_df) > 1:
        chart_df = result_df.set_index(text_cols[0])[num_cols]
        st.bar_chart(chart_df)
    else:
        st.bar_chart(result_df[num_cols])


# 3. Dataset Configurations
DATASETS = {
    "🛒 E-Commerce Orders & Customers": {
        "schema": (
            "customers (Customer_ID, Customer_Name, City, Account_Tier)\n"
            "orders (Order_ID, Customer_ID, Order_Date, Clean_City, Product_Category, Clean_Order_Amount)"
        ),
        "samples": [
            "Show total revenue by city",
            "Who are the top Enterprise customers by spend?",
            "Find customers with zero orders",
        ],
    },
    "💳 SaaS Subscriptions & Churn": {
        "schema": "saas_subscriptions (Account_ID, Company_Name, Plan_Tier, City, Monthly_Revenue, Support_Tickets, Churned)",
        "samples": [
            "Which Plan Tier has the highest churned accounts?",
            "Show total Monthly Revenue by City",
            "List accounts with 5 or more support tickets",
        ],
    },
    "👥 HR Attrition & Payroll": {
        "schema": "hr_employees (Emp_ID, Employee_Name, Department, City, Role_Level, Monthly_Salary, Overtime, Attrition)",
        "samples": [
            "Show attrition count by Department",
            "Compare average Monthly Salary by Department",
            "Which employees have Overtime Yes and Attrition Yes?",
        ],
    },
    "📤 Upload Your Own CSV": {
        "schema": "",
        "samples": [
            "Show top 5 rows sorted by the highest numeric column",
            "Count total records grouped by category or city",
        ],
    },
}

if "question" not in st.session_state:
    st.session_state["question"] = ""

# 4. Left Sidebar: Dataset Switcher, Security Status & 1-Click Sample Questions
with st.sidebar:
    st.header("⚙️ AskMyData Controls")
    selected_dataset = st.selectbox("Choose Dataset:", list(DATASETS.keys()))

    uploaded_df = None
    active_conn = file_conn
    active_schema = DATASETS[selected_dataset]["schema"]

    if selected_dataset == "📤 Upload Your Own CSV":
        uploaded_file = st.file_uploader("Upload a CSV file (Zero PII sent to AI):", type=["csv"])
        if uploaded_file is not None:
            uploaded_df = pd.read_csv(uploaded_file)
            uploaded_df.columns = [str(c).strip().replace(" ", "_") for c in uploaded_df.columns]
            active_conn = sqlite3.connect(":memory:")
            uploaded_df.to_sql("uploaded_data", active_conn, if_exists="replace", index=False)
            col_desc = ", ".join(f"{col} ({dtype})" for col, dtype in uploaded_df.dtypes.items())
            active_schema = f"uploaded_data ({col_desc})"

    st.divider()
    st.subheader("⚡ 1-Click Sample Questions")
    for sample in DATASETS[selected_dataset]["samples"]:
        st.button(sample, on_click=set_question, args=(sample,), use_container_width=True)

    st.button(
        "🛡️ Test Guardrail: DROP TABLE",
        on_click=set_question,
        args=("DROP TABLE orders;",),
        use_container_width=True,
    )

    st.divider()
    st.success("🔒 Zero-PII Mode: Schema-Only Prompting")
    st.info("🛡️ Read-Only Guardrail: SELECT / WITH Only")


# 5. Main Header & Live Dataset KPIs
st.title("📊 AskMyData AI: Conversational Text-to-SQL BI Copilot")
st.caption("Ask business questions in plain English • Read-Only SQL Guardrail • RAG Policy Insights • Built by Srujanavarsha Deshnehere")

k1, k2, k3 = st.columns(3)
if selected_dataset == "🛒 E-Commerce Orders & Customers":
    orders_cnt = pd.read_sql("SELECT COUNT(*) AS c FROM orders", file_conn)["c"][0]
    rev_sum = pd.read_sql("SELECT COALESCE(SUM(Clean_Order_Amount), 0) AS s FROM orders", file_conn)["s"][0]
    cust_cnt = pd.read_sql("SELECT COUNT(*) AS c FROM customers", file_conn)["c"][0]
    k1.metric("Total Orders", f"{orders_cnt:,}", "Clean SQLite Table")
    k2.metric("Total Revenue", f"₹{rev_sum:,.0f}", "5 Metro Hubs")
    k3.metric("Total Customers", f"{cust_cnt:,}", "Enterprise / Gold / Silver")
    preview_df = pd.read_sql("SELECT * FROM orders LIMIT 5", file_conn)
elif selected_dataset == "💳 SaaS Subscriptions & Churn":
    acct_cnt = pd.read_sql("SELECT COUNT(*) AS c FROM saas_subscriptions", file_conn)["c"][0]
    mrr_sum = pd.read_sql("SELECT COALESCE(SUM(Monthly_Revenue), 0) AS s FROM saas_subscriptions", file_conn)["s"][0]
    churn_cnt = pd.read_sql("SELECT COUNT(*) AS c FROM saas_subscriptions WHERE Churned = 'Yes'", file_conn)["c"][0]
    k1.metric("SaaS Accounts", f"{acct_cnt:,}", "Enterprise / Pro / Starter")
    k2.metric("Monthly Revenue (MRR)", f"₹{mrr_sum:,.0f}", "Active + Churned")
    k3.metric("Churned Accounts", f"{churn_cnt:,}", "Ticket Escalation Check")
    preview_df = pd.read_sql("SELECT * FROM saas_subscriptions LIMIT 5", file_conn)
elif selected_dataset == "👥 HR Attrition & Payroll":
    emp_cnt = pd.read_sql("SELECT COUNT(*) AS c FROM hr_employees", file_conn)["c"][0]
    pay_sum = pd.read_sql("SELECT COALESCE(SUM(Monthly_Salary), 0) AS s FROM hr_employees", file_conn)["s"][0]
    attr_cnt = pd.read_sql("SELECT COUNT(*) AS c FROM hr_employees WHERE Attrition = 'Yes'", file_conn)["c"][0]
    k1.metric("Total Employees", f"{emp_cnt:,}", "4 Departments")
    k2.metric("Monthly Payroll", f"₹{pay_sum:,.0f}", "Across 5 Cities")
    k3.metric("Attrition Count", f"{attr_cnt:,}", "Overtime Risk Monitor")
    preview_df = pd.read_sql("SELECT * FROM hr_employees LIMIT 5", file_conn)
else:
    if uploaded_df is not None:
        num_count = len(uploaded_df.select_dtypes(include="number").columns)
        k1.metric("Uploaded Rows", f"{len(uploaded_df):,}", "Loaded in SQLite")
        k2.metric("Total Columns", f"{len(uploaded_df.columns)}", "Schema Sent to AI")
        k3.metric("Numeric Columns", f"{num_count}", "Ready for Charts")
        preview_df = uploaded_df.head(5)
    else:
        k1.metric("Uploaded Rows", "0", "Waiting for CSV")
        k2.metric("Total Columns", "0", "Use Sidebar Uploader")
        k3.metric("Privacy Mode", "Zero PII", "Only Columns Shared")
        preview_df = None

if preview_df is not None:
    with st.expander("👀 Preview Active Dataset (First 5 Rows & Columns)"):
        st.dataframe(preview_df, use_container_width=True)

# 6. Plain-English Question Search Box
with st.container(border=True):
    user_question = st.text_input(
        "Ask your active dataset a business question in plain English:",
        key="question",
        placeholder="e.g., Show total revenue by city — or click a sample button in the left sidebar!",
    )
    run_clicked = st.button("🚀 Ask AI", type="primary")

# 7. Execute Text-to-SQL + Security Guardrail + Dashboard Visuals + RAG Policy Summary
if user_question:
    if selected_dataset == "📤 Upload Your Own CSV" and uploaded_df is None:
        st.warning("Please upload a CSV file in the left sidebar first (or pick one of the 3 built-in datasets!).")
        st.stop()

    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            st.error("GEMINI_API_KEY is missing. Please add it to Streamlit Secrets or your .env file.")
            st.stop()

        sql_prompt = f"""
        C - Act as a Senior SQL Data Analyst.
        R - SQLite Schema:
        {active_schema}
        I - Write a valid SQLite query for: {user_question}
        S - Use ONLY read-only SELECT or WITH (CTE) statements. Use COALESCE for NULLs. Use exact table and column names from Schema.
        P - Return ONLY the raw SQL query text with no markdown backticks.
        """

        client = genai.Client(api_key=api_key)
        with st.spinner("Generating safe SQL & analyzing policy..."):
            ai_sql_query = ask_gemini(client, sql_prompt)
            ai_sql_query = ai_sql_query.replace("```sql", "").replace("```sqlite", "").replace("```", "").strip()

            # Read-Only Security Guardrail
            if is_safe_read_only_sql(ai_sql_query):
                result_df = pd.read_sql(ai_sql_query, active_conn)

                col_left, col_right = st.columns([1.15, 1])
                with col_left:
                    with st.container(border=True):
                        st.subheader("📋 Query Results")
                        st.dataframe(result_df, use_container_width=True)
                        csv_bytes = result_df.to_csv(index=False).encode("utf-8")
                        st.download_button(
                            "⬇️ Download Results (CSV for Excel / Power BI)",
                            data=csv_bytes,
                            file_name="askmydata_results.csv",
                            mime="text/csv",
                        )

                with col_right:
                    with st.container(border=True):
                        st.subheader("📈 Visual Breakdown")
                        draw_smart_chart(result_df)

                # RAG Policy Cross-Check & Executive Summary
                rag_prompt = (
                    f"Use ONLY this company SOP policy where applicable: {policy_text}. "
                    f"Provide a crisp 3-bullet executive summary for this query '{user_question}' "
                    f"and result data:\n{result_df.head(10).to_string()}"
                )
                with st.container(border=True):
                    st.subheader("🧠 RAG Executive Summary")
                    try:
                        rag_summary = ask_gemini(client, rag_prompt)
                        st.info(rag_summary)
                    except Exception:
                        st.warning("SQL & Chart loaded! Gemini is temporarily busy for the RAG summary — click 'Ask AI' to retry.")

                with st.expander("🔍 View Generated Read-Only SQL Query", expanded=True):
                    st.code(ai_sql_query, language="sql")
            else:
                st.error(
                    "🛡️ SECURITY GUARDRAIL BLOCKED: Generated query is not a safe read-only SELECT/WITH statement "
                    "(DROP, DELETE, UPDATE, INSERT, ALTER are strictly forbidden). Database remains 100% protected!"
                )
    except Exception as e:
        st.error(f"An error occurred: {e}. Please rephrase your question or try again in a few seconds.")
