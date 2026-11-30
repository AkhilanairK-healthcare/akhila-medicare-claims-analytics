"""Make a small demo DB for Streamlit Cloud.
Full medicare.db is 1.25 GB and cannot go to GitHub.
This makes medicare_sample.db with 10,000 random rows:
  Inpatient 1,000, Outpatient 2,000, Carrier 7,000
Random, not the first 10,000 rows. Demo only - full results are in sql/q01-q13.
Run: python make_sample_db.py
"""
import sqlite3
import os

SRC = "medicare.db"
DST = "medicare_sample.db"

if os.path.exists(DST):
    os.remove(DST)

src = sqlite3.connect(f"file:{SRC}?mode=ro", uri=True)
dst = sqlite3.connect(DST)

# Copy the table structure, no rows yet
cols = src.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='all_claims'").fetchone()[0]
dst.execute(cols)
dst.commit()

for claim_type, n in [("Inpatient", 1000), ("Outpatient", 2000), ("Carrier", 7000)]:
    rows = src.execute(
        "SELECT * FROM all_claims WHERE claim_type = ? ORDER BY RANDOM() LIMIT ?",
        (claim_type, n),
    ).fetchall()
    dst.executemany(
        "INSERT INTO all_claims VALUES (?,?,?,?,?,?,?,?)", rows
    )
    print(claim_type, "sampled:", len(rows))

dst.commit()
total, paid = dst.execute("SELECT COUNT(*), SUM(paid_amt) FROM all_claims").fetchone()
print("Sample total claims:", total)
print("Sample total paid:", paid)
print("Sample file:", DST, os.path.getsize(DST), "bytes")
src.close()
dst.close()
