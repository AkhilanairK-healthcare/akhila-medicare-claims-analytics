"""Data quality checks - counts + %, based on actual fields. Locked MVP spec.
Run against medicare.db / all_claims. Do NOT assume code formats not in the data dictionary.
"""
import sqlite3
import pandas as pd

CHECKS = [
    ("total_claims", "SELECT COUNT(*) AS n FROM all_claims"),
    ("missing_paid_amt", "SELECT COUNT(*) AS n FROM all_claims WHERE paid_amt IS NULL"),
    ("zero_paid_claims", "SELECT COUNT(*) AS n FROM all_claims WHERE paid_amt = 0"),
    ("duplicate_claim_ids", "SELECT COUNT(*) AS n FROM (SELECT claim_id FROM all_claims GROUP BY claim_id HAVING COUNT(*) > 1)"),
    ("missing_claim_type", "SELECT COUNT(*) AS n FROM all_claims WHERE claim_type IS NULL OR claim_type = ''"),
]

def run_checks(db_path: str) -> pd.DataFrame:
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    rows = []
    total = pd.read_sql_query("SELECT COUNT(*) AS n FROM all_claims", conn).iloc[0, 0]
    for name, sql in CHECKS:
        n = pd.read_sql_query(sql, conn).iloc[0, 0]
        rows.append({"check": name, "count": int(n), "pct_of_total": round(100 * int(n) / total, 2) if total else 0})
    conn.close()
    return pd.DataFrame(rows)
