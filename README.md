# AskMyData AI — Conversational Text-to-SQL BI Copilot & RAG Engine

> **Turn plain-English business questions into safe SQL queries, interactive charts, downloadable CSVs, and policy-backed executive summaries in seconds.**

🔗 **Live App Link:** [https://askmydata-ai-srujana.streamlit.app](https://askmydata-ai-srujana.streamlit.app)  
👩‍💻 **Author:** Srujanavarsha Deshnehere — Data & AI Analyst (`SQL | Python | Power BI | GenAI Analytics`)

---

## 🎯 Business Problem & Solution
* **The Problem:** Non-technical managers often wait days for analysts to write ad-hoc SQL queries, export tables, and cross-check company SOP policies manually.
* **The Solution:** **AskMyData AI (v2.0)** provides a widescreen executive dashboard with **3 built-in business datasets + Custom CSV upload**, letting any manager type (or 1-click select) a question and instantly receive:
  1. **Transparent Read-Only SQL** generated via the **C-R-I-S-P** prompting framework.
  2. **Side-by-Side Table, Visual Chart & CSV Download** powered by `SQLite`, `Pandas`, and `Streamlit`.
  3. **Policy-Grounded Executive Summary (RAG)** cross-checked against official company SOP rules (`company_policy.txt`).

---

## 📊 Supported Datasets (Multi-Dataset Switcher + Custom CSV)
1. **🛒 E-Commerce Orders & Customers:** Multi-table `customers` & `orders` relational schema across 5 Indian metro hubs.
2. **💳 SaaS Subscriptions & Churn:** Account tier, Monthly Recurring Revenue (`MRR`), support tickets, and churn flags.
3. **👥 HR Attrition & Payroll:** Department, city, salary, overtime, and employee attrition monitoring.
4. **📤 Upload Your Own CSV:** Dynamically loads any custom `.csv` into an in-memory SQLite table using schema-only prompting (**Zero PII shared**).

---

## 🏗️ System Architecture
```text
Plain-English Question or 1-Click Sample Prompt (Streamlit Executive UI)
        │
        ▼
Gemini Flash (3.8 / Fallback) + C-R-I-S-P Prompt (Schema-Only — Zero PII!)
        │
        ▼
Read-Only Security Guardrail (Allows ONLY SELECT / WITH; blocks DROP/DELETE/UPDATE/INSERT/ALTER)
        │
        ▼
SQLite Database / In-Memory CSV ──► Pandas Table + Smart Bar Chart + CSV Export
        │
        ▼
RAG Policy Cross-Check (company_policy.txt) ──► Executive Summary
```

---

## 🔒 Security, Governance & Error Handling
* **Zero PII Shared with AI:** Only the database schema (table & column names) is sent to Gemini — never raw customer emails, phone numbers, or sensitive rows.
* **Read-Only SQL Guardrail:** Enforces `SELECT` / `WITH` queries only and blocks destructive commands (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `TRUNCATE`).
* **Resilient Error & Spike Handling:** Multi-model fallback + `try / except` with `st.error()` banners prevent crashes on temporary API traffic spikes or invalid inputs.
* **Secrets Management:** API keys are loaded via `os.getenv("GEMINI_API_KEY")` (Streamlit Secrets in cloud) and blocked from GitHub via `.gitignore`.

---

## 📂 Project Files
| File | Purpose |
| :--- | :--- |
| `app.py` | Widescreen Streamlit BI web app (Multi-Dataset + CSV Upload + Text-to-SQL + Guardrails + RAG) |
| `requirements.txt` | External Python libraries (`streamlit`, `pandas`, `google-genai`) for cloud deployment |
| `company_data.db` | SQLite database (`customers`, `orders`, `saas_subscriptions`, `hr_employees`) |
| `company_policy.txt` | E-Commerce, SaaS, HR & AI Governance SOP document used for RAG |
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
