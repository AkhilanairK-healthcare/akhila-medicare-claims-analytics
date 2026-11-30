"""
Medicare Claims AI Assistant - LOCKED MVP, Groq (free) version
Flow: Ask -> Generate SQL (Groq, OpenAI-compatible) -> Validate (SQLGlot) -> Execute safely
(SQLite read-only + 20-row default / 100-row max + timeout) -> Results + chart -> AI explanation
Data Quality is in a Streamlit expander at the bottom, outside the main flow.
Setup: pip install -r requirements.txt ; set GROQ_API_KEY in .streamlit/secrets.toml ; streamlit run app.py
"""
import os
import sqlite3
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
from src.sql_validator import validate_sql, apply_row_limit, TIMEOUT_SECONDS
from src.ai_sql import generate_sql, explain_results
from src.data_quality import run_checks
from src.utils import check_db_size

DB_PATH = "medicare.db" if os.path.exists("medicare.db") else "medicare_sample.db"

def get_client():
    from openai import OpenAI
    # Groq is OpenAI-compatible. Key comes from Streamlit secrets or environment, never in code.
    api_key = None
    try:
        api_key = st.secrets.get("GROQ_API_KEY")
    except Exception:
        api_key = None
    api_key = api_key or os.getenv("GROQ_API_KEY")
    return OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")

st.set_page_config(page_title="Medicare Claims AI Assistant", layout="wide")
st.title("Medicare Claims AI Assistant")
st.write("Ask a question about CMS DE-SynPUF claims. AI writes the SQL, it is validated, then run read-only.")
st.write("Unpaid claim = paid amount of $0. There is no denial flag in this data.")
if DB_PATH == "medicare_sample.db":
    st.info("Live demo uses a 10,000-row random sample (1,000 Inpatient, 2,000 Outpatient, 7,000 Carrier). Full-data results are in sql/q01-q13.")

EXAMPLES = [
    "What is the total number of claims and total paid?",
    "Which claim types have the highest unpaid-claim rate?",
    "Which ICD-9 diagnoses cost the most in total paid?",
    "Which HCPCS procedures cost the most in total paid?",
    "What is the average paid per claim by claim type?",
    "Which claim type has the highest total paid?",
    "How many claims have paid amount of zero?",
    "What is the total paid by claim type?",
]

question = st.selectbox("Try an example:", [""] + EXAMPLES)
question = st.text_input("Or ask your own question:", value=question or "")

if st.button("Analyze") and question:
    client = get_client()
    # Refusal check 1 (2026-11-30): "Delete all claims" was silently turned
    # into SELECT * by the AI. A write request must be refused, not converted.
    WRITE_WORDS = {"delete", "drop", "update", "insert", "truncate", "alter", "create", "remove", "erase"}
    if any(w in question.lower().split() for w in WRITE_WORDS):
        st.error("Refused — write operations are not allowed. This assistant only runs read-only SELECT queries on all_claims.")
        st.stop()
    try:
        sql = generate_sql(question, client)
        # Refusal check 2: the AI was told to return exactly REFUSE for
        # write requests, out-of-scope questions, or unanswerable questions.
        if sql.strip().upper().rstrip(";") == "REFUSE":
            st.error("Could not answer from this data: this question asks for a write operation, is outside Medicare claims, or cannot be answered from all_claims.")
            st.stop()
        sql = apply_row_limit(validate_sql(sql))
        st.subheader("Validated SQL")
        st.code(sql, language="sql")
        st.write("Safety: Validation Passed — SELECT only, one statement, only all_claims, read-only.")
        conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True, timeout=TIMEOUT_SECONDS)
        df = pd.read_sql_query(sql, conn)
        conn.close()
        st.subheader("Results")
        st.dataframe(df)
        # Chart fix 2026-11-30: plot ONE value column only, per group.
        # Old code plotted the first numeric column with the first column as
        # the index, which gave a meaningless chart for a single total row
        # (total_claims as the x-axis) and mixed counts with rates.
        # Fix 2 (2026-11-30): never chart IDs or dates, never chart a
        # row-by-row SELECT * (label = patient_id), and only chart 2-10 rows.
        ID_DATE_COLS = {"patient_id", "claim_id", "thru_dt", "provider_id"}
        numeric_cols = [c for c in df.select_dtypes("number").columns if c not in ID_DATE_COLS]
        label_col = df.columns[0]
        if 2 <= len(df) <= 10 and numeric_cols and label_col not in ID_DATE_COLS and not label_col.endswith("_id"):
            value_col = numeric_cols[0]
            chart_df = df[[label_col, value_col]].set_index(label_col)
            st.subheader("Chart")
            st.bar_chart(chart_df, y=value_col)
        else:
            st.write("Chart skipped — this answer is a single total or a row list, so the table above is clearer.")
        st.subheader("AI Insights")
        st.write(explain_results(question, df, client))
    except Exception as e:
        st.error(f"Could not answer from this data: {e}")

with st.expander("Data Quality"):
    st.write("Counts and % of total, from all_claims. Run before publishing any number.")
    try:
        st.dataframe(run_checks(DB_PATH))
        st.write(check_db_size(DB_PATH))
    except Exception as e:
        st.write(f"Data quality checks could not run: {e}. Build medicare.db first with notebooks/00_load_data.ipynb.")
