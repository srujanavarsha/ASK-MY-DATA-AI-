# AskMyData AI — Conversational Text-to-SQL BI Copilot & RAG Engine

> **Turn plain-English business questions into safe SQL queries, interactive charts, and policy-backed executive summaries in seconds.**

🔗 **Live App Link:** [https://askmydata-ai-srujana.streamlit.app](https://askmydata-ai-srujana.streamlit.app)  
👩‍💻 **Author:** Srujanavarsha Deshnehere — Data & AI Analyst (`SQL | Python | Power BI | GenAI Analytics`)

---

## 🎯 Business Problem & Solution
* **The Problem:** Non-technical managers often wait days for analysts to write ad-hoc SQL queries, export tables, and cross-check company SOP policies manually.
* **The Solution:** **AskMyData AI** lets any manager type a business question in plain English and instantly receive:
  1. **Transparent SQL Code** generated via the **C-R-I-S-P** prompting framework.
  2. **Interactive Table & Visual Bar Chart** powered by `SQLite`, `Pandas`, and `Streamlit`.
  3. **Policy-Grounded Executive Summary (RAG)** cross-checked against official company SOP rules (`company_policy.txt`).

---

## 🏗️ System Architecture
```text
Plain-English Question (Streamlit UI)
        │
        ▼
Gemini 3.8 Flash + C-R-I-S-P Prompt (Schema-Only — Zero PII!)
        │
        ▼
Read-Only Security Guardrail (Allows ONLY SELECT / WITH; blocks DROP/DELETE/UPDATE/INSERT/ALTER)
        │
        ▼
SQLite Database (company_data.db) ──► Pandas DataFrame + Streamlit Table & Bar Chart
        │
        ▼
RAG Policy Cross-Check (company_policy.txt) ──► Executive Summary
```

---

## 🔒 Security, Governance & Error Handling
* **Zero PII Shared with AI:** Only the database schema (table & column names) is sent to Gemini — never raw customer emails, phone numbers, or sensitive records.
* **Read-Only SQL Guardrail:** Enforces `SELECT` / `WITH` queries only and actively blocks destructive statements (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`).
* **Graceful Error Handling:** Wrapped in `try / except` with `st.error()` banners so invalid inputs or missing API keys never crash the live web app.
* **Secrets Management:** API keys are loaded securely via `os.getenv("GEMINI_API_KEY")` (from `.env` locally or **Streamlit Secrets** in production) and excluded from GitHub via `.gitignore`.

---

## 📂 Project Files
| File | Purpose |
| :--- | :--- |
| `app.py` | Complete Streamlit web application integrating Text-to-SQL, guardrails, charts & RAG summary |
| `requirements.txt` | External Python libraries (`streamlit`, `pandas`, `google-genai`) for cloud deployment |
| `company_data.db` | Sample SQLite database (`customers` & `orders` tables across Indian metro hubs) |
| `company_policy.txt` | Company SLA, refund, VIP tier & governance SOP document used for RAG |
| `AskMyData_AI_Module1_SQL_Engine.sql` | Standalone SQL data-cleaning CTE & `DENSE_RANK()` regional ranking pipeline |
| `AskMyData_AI_Module2_NLP_Engine.py` | Customer review sentiment & defect-tagging NLP pipeline (`Pandas` + Gemini) |
| `AskMyData_AI_Module3_TextToSQL_Agent.py` | Core Text-to-SQL agent prototype with read-only security guardrails |
| `.gitignore` | Blocks `.env`, secrets, and cache files from public upload |

---

## 🚀 How to Run Locally
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set your `GEMINI_API_KEY` environment variable (or add it in Streamlit Cloud **Advanced Settings → Secrets**).
3. Launch the app:
   ```bash
   streamlit run app.py
   ```
