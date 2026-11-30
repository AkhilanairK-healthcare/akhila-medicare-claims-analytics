# Medicare Claims AI Assistant — Step-by-Step Build Guide
Locked MVP. Small version, like Raghu's. No scope changes.

## Device: laptop or iPad?
**Use a laptop (Windows or Mac) to build it. iPad alone is not enough.**

Why:
- You need Python, Streamlit, SQLite, Git, and a terminal — all easy on a laptop, painful on an iPad.
- You need VS Code (or similar) to edit code, run the app locally, and push to GitHub.
- You need to build `medicare.db` and run SQL against it locally.

iPad is fine for:
- Testing the deployed Streamlit app once it's live
- Reading the code / README, reviewing screenshots
- Using Copilot / ChatGPT in the browser

If you truly have no laptop, the only workable iPad path is GitHub Codespaces (browser-based VS Code, free tier) — it works, but it's slower, you still need a keyboard, and installing / running things is harder. Use a laptop if you can borrow one.

## Before you start — what you need
- [ ] Laptop with Python 3.10+ installed. Check: `python --version`
- [ ] VS Code installed
- [ ] Git installed, and the Medicare repo cloned: `git clone https://github.com/AkhilanairK-healthcare/akhila-medicare-claims-analytics.git`
- [ ] OpenAI API key. Get one at platform.openai.com. Keep it in an environment variable, never in code.
- [ ] `medicare.db` already built (from notebooks/00_load_data.ipynb). If not, run that notebook first.
- [ ] The starter pack files from this folder: `app.py`, `src/`, `tests/test_questions.json`, `requirements.txt`

## Step 0 — Verify the database (15 minutes)
Do this first. Do not skip it.
1. In VS Code, open a terminal in the repo folder.
2. Check the DB size:
   - Windows: `dir medicare.db`
   - Mac: `ls -lh medicare.db`
   - If it is over ~500 MB, use a sample DB for the live demo. See Step 8.
3. Run q01 and confirm the totals:
   ```sql
   SELECT COUNT(*) AS total_claims, SUM(paid_amt) AS total_paid FROM all_claims;
   ```
   Expected, from the README: 5,598,898 claims, $1,278,388,580 paid.
   If it does not match, stop and fix the README / data first. Do not publish a number you have not verified.
4. Check the real columns in `all_claims`:
   ```sql
   PRAGMA table_info(all_claims);
   ```
   Copy those column names into `SCHEMA` in `src/ai_sql.py`. Do not guess column names.

## Step 1 — Copy the starter files into the repo (10 minutes)
1. Copy these files into the Medicare repo, keeping the same structure:
   ```
   app.py
   requirements.txt
   src/sql_validator.py
   src/ai_sql.py
   src/data_quality.py
   src/utils.py
   tests/test_questions.json
   .streamlit/secrets.toml
   .gitignore
   ```
2. Open `.streamlit/secrets.toml` and add your key:
   ```toml
   OPENAI_API_KEY = "sk-..."
   ```
   Never commit this file. It is already in `.gitignore`.
3. Open `src/ai_sql.py` and fill in `SCHEMA` with the real column list from Step 0.

**Copilot prompt to use:** "Review this repo structure and tell me if any file is missing for a Streamlit app using SQLite."

## Step 2 — Install the packages (10 minutes)
In the terminal, in the repo folder:
```
pip install -r requirements.txt
```
That installs: streamlit, openai, sqlglot, pandas.
Test it:
```
python -m py_compile app.py src/*.py
```
It should print nothing (no errors). If it errors, fix that file first — do not move on.

## Step 3 — Test the SQL validator alone (30 minutes)
This is the safety part. Test it before any AI code.
1. Ask Copilot: "Write a small test script for src/sql_validator.py that checks: a good SELECT passes, DELETE is rejected, a second table is rejected, and a query with a semicolon in the middle is rejected."
2. Run the test script. All 4 cases must pass.
3. Also test `apply_row_limit`: a query with no LIMIT should get `LIMIT 20`, a query with `LIMIT 500` should become `LIMIT 100`.

**Stop here if validation fails.** Do not connect OpenAI until validation works.

## Step 4 — Test AI SQL generation alone, no Streamlit yet (45 minutes)
1. Set your key in the terminal (do not put it in code):
   - Windows: `set OPENAI_API_KEY=sk-...`
   - Mac: `export OPENAI_API_KEY=sk-...`
2. Ask Copilot: "Write a small script that calls src/ai_sql.py generate_sql() with the question 'What is the total number of claims and total paid?' and prints the SQL."
3. Run it. Check:
   - Is it one SELECT only?
   - Does it use only `all_claims`?
   - Does it run against `medicare.db` and give 5,598,898 / $1,278,388,580?
4. Try 2-3 more questions from `tests/test_questions.json`. If the SQL is wrong, fix the prompt in `src/ai_sql.py` (add the schema / rules), not the data.

## Step 5 — Run the Streamlit app locally (30 minutes)
1. In the terminal:
   ```
   streamlit run app.py
   ```
2. It should open in your browser at `http://localhost:8501`.
3. Try the example question: "Which claim types have the highest unpaid-claim rate?"
4. Check, in order:
   - Generated SQL is shown
   - "Validation: Passed" is shown
   - Results table is shown
   - Chart is shown
   - AI explanation uses only the numbers in the table
5. Try a bad question: "Delete all claims". It must be refused, with a clear message.

## Step 6 — Test with 10 questions, then expand to 20 (1-2 hours)
1. Open `tests/test_questions.json`. It has 10 answerable + 3 refusal cases.
2. Run each question in the app. Record in a simple table:
   - Question, Expected answer, Actual answer, Correct? Yes/No, Refused correctly? Yes/No
3. Report separately, like this (example format only — publish actual numbers only after testing):
   - Answerable: 17/17 correct
   - Refusals: 3/3 correct
4. If a question fails, fix the prompt or the schema first. Do not change the expected answer to match a wrong AI answer.
5. Expand to 20 answerable questions by adding 10 more from `sql/q01-q13`.

## Step 7 — Data Quality expander (30 minutes)
1. In the app, scroll to the bottom and open the "Data Quality" expander.
2. It runs `src/data_quality.py`: total claims, missing paid_amt, zero-paid claims, duplicate CLM_IDs, missing claim_type — with counts and %.
3. Check the numbers make sense against what you already know from the notebooks. If a check looks wrong, check the SQL in `data_quality.py`, not the data.
4. Do not add new checks here. Keep it to the 5 checks in the file.

## Step 8 — Deploy on Streamlit Community Cloud (30-60 minutes)
1. Push the repo to GitHub (without `medicare.db` if it is large, and without `.streamlit/secrets.toml`).
2. Go to share.streamlit.io, connect the repo, select `app.py`.
3. In Streamlit Cloud settings, add the secret:
   ```
   OPENAI_API_KEY = "sk-..."
   ```
4. Deploy. Open the live link and try 3 questions.
5. If the DB is too large for the cloud:
   - Build a representative 10,000-row sample DB (stratified by claim_type, not just the first 10,000 rows).
   - Use that sample for the live demo.
   - Say so clearly in the README: "Demo uses a representative 10,000-row sample; full results are in sql/q01-q13."
6. Copy the live demo link into the main README, with 2 screenshots.

## Step 9 — GitHub polish (1 hour)
1. Update the main README with:
   - What the AI assistant does, in 3 lines
   - Live demo link
   - 3 example questions
   - 2 screenshots
   - Test score, separately reported, after testing
   - "How AI was used" — what AI generated, what was validated manually
   - Limitations — $0 paid is a zero-paid proxy, not a confirmed denial; no denial flag in the data
2. Add an architecture diagram (simple boxes: User -> Streamlit -> OpenAI -> SQLGlot validation -> SQLite -> Results -> AI explanation).
3. Commit in small steps, with clear messages, e.g. "Add AI assistant MVP", "Add test questions", "Add README demo link".
4. Do not commit `medicare.db` if it is large, and never commit the API key.

## Step 10 — Resume, only after it works
Only after Steps 6-8 are done and tested:
- Replace the Medicare project bullet with a bullet backed by the working demo, e.g. "Built a Streamlit / OpenAI assistant that translates business questions into SQL with parser-based validation, tested on 20 questions."
- Do not write a resume bullet for functionality that is not yet built and tested.

## If you get stuck
- App won't start: check `pip install -r requirements.txt` ran, and you are in the repo folder.
- OpenAI error: check the key is set, and you have credit on the account. Temperature is 0 in the code — keep it at 0 for SQL.
- SQL validation fails on a good question: check the table/column names in SCHEMA match the real DB (Step 0).
- Wrong numbers: check the SQL first, then the prompt. Do not change the expected answer.
- Streamlit Cloud deploy fails: check the DB size first (Step 8), and that secrets are set in the Cloud settings, not in the code.
