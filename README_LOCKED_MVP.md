# Medicare Claims AI Assistant — LOCKED MVP
No more scope changes for now.

## Final stack
Streamlit, SQLite (medicare.db), OpenAI API (direct, no LangChain), SQLGlot, Pandas, GitHub, Streamlit Community Cloud.

## Main flow
1. Ask a question
2. Generate SQL — OpenAI API
3. Validate SQL — SQLGlot + safety restrictions
4. Execute safely — SQLite read-only + default 20 rows / max 100 rows + timeout
5. Display results — table + chart
6. AI explanation — based on actual query results only

Data Quality is in a Streamlit expander at the bottom, outside the main flow.

## Three differentiators (locked)
- **Test score, reported separately:** answerable accuracy and refusal accuracy. Example format only: 17/17 answerable, 3/3 refusals. Publish actual numbers only after testing.
- **Query protection:** default 20 rows, maximum 100 rows, execution timeout.
- **Deployment:** check DB size first; use a sample DB for the live demo if necessary. Full results are in sql/q01-q13.

## File structure
```
medicare-claims-analysis/
├── app.py
├── medicare.db
├── requirements.txt
├── README.md
├── .gitignore
├── src/
│   ├── sql_validator.py
│   ├── ai_sql.py
│   ├── data_quality.py
│   └── utils.py
├── tests/
│   └── test_questions.json
├── .streamlit/
│   └── secrets.toml
├── sql/
└── notebooks/
```
API keys are never committed. `.streamlit/secrets.toml` is excluded from Git.

## Phase 1 checklist
- [ ] Open the existing GitHub repository.
- [ ] Inspect current folders and files.
- [ ] Verify the database file and its size.
- [ ] Run q01 and confirm totals (README says 5,598,898 claims, $1,278,388,580 paid — verify against medicare.db).
- [ ] Create the starter files.
- [ ] Build the app incrementally.

## Important labels
- $0 paid = zero-paid claim / unpaid-payment proxy, NOT a confirmed denial. The data has no denial flag.
