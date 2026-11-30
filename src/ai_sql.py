"""Groq API - free, OpenAI-compatible, no LangChain. Locked MVP spec. Temperature 0 for SQL.
Model: openai/gpt-oss-120b (Groq recommended replacement - llama-3.3-70b-versatile was shut down Aug 16, 2026)
"""
SCHEMA = """
Table: all_claims
Columns: patient_id, claim_id, thru_dt, paid_amt, diag1, hcpcs1, provider_id, claim_type
Notes:
- diag1 is the first ICD-9 diagnosis code.
- hcpcs1 is the first HCPCS procedure code.
- thru_dt is the claim end date, in YYYYMMDD form like 20091213 (Dec 13, 2009) - NOT YYYY-MM-DD. Use substr(CAST(thru_dt AS TEXT), 1, 4) for the claim year. Do NOT use strftime('%Y', thru_dt) - it returns NULL.
- Unpaid claim = paid_amt = 0. There is NO denial flag; this is a proxy, not a denial rate.
- claim_type is Inpatient, Outpatient, or Carrier.
- There is NO chronic-condition column and NO DRG column in all_claims. Do not use diag1 as a chronic condition, and do not invent a DRG column. If a question needs chronic conditions or DRGs, return REFUSE.
"""

MODEL = "openai/gpt-oss-120b"

def generate_sql(question: str, client) -> str:
    prompt = f"""You write SQLite SQL for a Medicare claims analyst.
Schema:
{SCHEMA}
Rules:
- Return ONLY one SELECT statement, no explanation, no markdown.
- Use only the tables and columns in the schema.
- Use CTEs / window functions where they help. Limit results to 20 rows unless the question asks for a total.
- If the question asks to delete, update, insert, drop, alter, create or truncate anything, or is not about Medicare claims at all, or cannot be answered from this one table, return exactly the word REFUSE and nothing else.
Question: {question}
"""
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    return resp.choices[0].message.content.strip().strip("`").replace("sql", "", 1).strip()

def explain_results(question: str, df, client) -> str:
    summary = df.head(20).to_string(index=False)
    prompt = f"""Explain these Medicare claims results in plain business English, in 3-4 lines.
Use ONLY the numbers in the table below. Do not invent numbers. State the limitation if the data cannot answer the question.
Question: {question}
Results:
{summary}
"""
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    return resp.choices[0].message.content.strip()
