# ============================================================================
# PROJECT: AskMyData AI - Conversational BI Copilot & Anomaly Intelligence
# MODULE 3: Safe Text-to-SQL AI Agent with Read-Only Security Guardrails
# AUTHOR: Srujanavarsha Deshnehere
# ============================================================================

import os
import sqlite3
import pandas as pd
from google import genai

def ask_database_with_ai(user_question: str):
    # Step 1: Connect to the SQLite Database
    conn = sqlite3.connect("company_data.db")

    # Step 2: Send ONLY the Schema (Never raw PII!) + User Question via C-R-I-S-P
    schema_info = """
    Table 1: customers (Customer_ID, Customer_Name, City, Account_Tier)
    Table 2: orders (Order_ID, Customer_ID, Order_Date, Clean_City, Product_Category, Clean_Order_Amount)
    """
    prompt = f"""
    C - Act as a Senior SQL Data Analyst.
    R - Database Schema: {schema_info}
    I - Write a valid SQLite query to answer this business question: {user_question}
    S - Use ONLY read-only SELECT or WITH (CTE) statements. Handle NULLs with COALESCE.
    P - Return ONLY the raw SQL query text.
    """

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    ai_sql_query = response.text.strip()

    # Step 3: Security Guardrail — Block DROP, DELETE, UPDATE, INSERT!
    upper_sql = ai_sql_query.upper()
    if (upper_sql.startswith("SELECT") or upper_sql.startswith("WITH")) and not any(
        bad in upper_sql for bad in ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER"]
    ):
        result_df = pd.read_sql(ai_sql_query, conn)
        return ai_sql_query, result_df
    else:
        raise ValueError("SECURITY ALERT: Only Read-Only SELECT / WITH queries are permitted!")
