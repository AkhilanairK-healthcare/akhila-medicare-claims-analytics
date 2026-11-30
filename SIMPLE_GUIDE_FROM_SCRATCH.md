# Medicare Claims AI Assistant — Simple Guide From Scratch

You need a laptop. iPad will not work for building this.

## What you need first
- A laptop (Windows or Mac)
- Internet
- Your GitHub account
- An OpenAI API key (you pay a little for use, like a phone recharge)

## Step 1 — Install 3 things on the laptop
1. **Python** — go to python.org, download, install. Tick the box "Add Python to PATH".
   Check it worked: open the black window (Terminal / Command Prompt) and type:
   ```
   python --version
   ```
   You should see a version number, like Python 3.12.
2. **VS Code** — go to code.visualstudio.com, download, install. This is where you will write code.
3. **Git** — go to git-scm.com, download, install. This is how you save code to GitHub.

## Step 2 — Get your project on the laptop
1. Open VS Code.
2. Open the Terminal in VS Code (top menu: Terminal > New Terminal).
3. Type this, then press Enter:
   ```
   git clone https://github.com/AkhilanairK-healthcare/akhila-medicare-claims-analytics.git
   ```
4. Then type:
   ```
   cd akhila-medicare-claims-analytics
   ```
   Now you are inside your project folder.

## Step 3 — Get your OpenAI key
1. Go to platform.openai.com, sign in.
2. Go to API keys, create a new key, copy it.
3. Keep it safe. Never put it in your code, and never share it.
4. You will paste it later in one safe file only.

## Step 4 — Copy the starter files I gave you
Copy these files into your project folder, in the same layout:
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
Open `.streamlit/secrets.toml` and paste your key there:
```
OPENAI_API_KEY = "sk-..."
```

## Step 5 — Check your data first
Your data file is called `medicare.db`. It was made by your notebook `00_load_data.ipynb`.
1. Check if the file is there, and how big it is.
   - If it is very big (over 500 MB), we will use a small sample later for the website. Don't worry for now.
2. Run this one check. Open the file `sql/q01_total_claims_paid.sql` and run it.
   It should say: 5,598,898 claims, $1,278,388,580 paid.
   If it does not match, stop here and fix the data first.

## Step 6 — Install the extra tools
In the Terminal in VS Code, type:
```
pip install -r requirements.txt
```
Wait until it finishes. This installs Streamlit, OpenAI, SQLGlot, and Pandas.
Then type:
```
python -m py_compile app.py src/*.py
```
If you see no error, you are good.

## Step 7 — Fill in the real table names
Open the file `src/ai_sql.py`.
Find the part called SCHEMA.
Put the real column names from your `all_claims` table there.
You can get them by running:
```sql
PRAGMA table_info(all_claims);
```
Do not guess the names.

## Step 8 — Test the safety part first
This part stops bad SQL from running. Test it before you test AI.
Ask Copilot in VS Code: "Write a small test for src/sql_validator.py"
Run the test. It should:
- Allow a normal SELECT question
- Block DELETE
- Block a table that is not allowed
- Block a query with two statements
If any test fails, fix it now. Do not go to the next step.

## Step 9 — Test the AI part, without the website yet
1. In the Terminal, set your key (do not put it in code):
   - Windows: `set OPENAI_API_KEY=sk-...`
   - Mac: `export OPENAI_API_KEY=sk-...`
2. Ask Copilot: "Write a small script that asks the AI for SQL for the question 'What is the total number of claims and total paid?' and prints the SQL."
3. Run it. Check:
   - Is it only one SELECT?
   - Does it use only the table `all_claims`?
   - Does it give the right total?

## Step 10 — Run the website on your laptop
In the Terminal, type:
```
streamlit run app.py
```
Your browser will open. You will see a page called "Medicare Claims AI Assistant".
1. Pick an example question, for example: "Which claim types have the highest unpaid-claim rate?"
2. Click Analyze.
3. You should see:
   - The SQL it made
   - "Validation: Passed"
   - A table with results
   - A chart
   - A short AI explanation, using only those numbers
4. Now try a bad question: "Delete all claims"
   It must say no, with a clear message.

## Step 11 — Test 10 questions
Open `tests/test_questions.json`. It has 10 good questions and 3 questions that should be refused.
Run each one in the app. Write down:
- Question
- What you expected
- What you got
- Correct? Yes / No
Report it in two parts:
- Good questions: how many correct out of 10
- Refused questions: how many correct out of 3
Later, add 10 more questions to make it 20.

## Step 12 — Check data quality
Scroll to the bottom of the app. Open "Data Quality".
It will show:
- Total claims
- Missing values
- Zero-paid claims (paid = $0)
- Duplicate claim IDs
- Missing claim type
Check if the numbers look right. Remember: $0 paid does NOT mean the claim was denied. There is no denial flag in this data.

## Step 13 — Put it on the internet for free
1. Save your work to GitHub:
   ```
   git add .
   git commit -m "Add AI assistant MVP"
   git push
   ```
   Do NOT push `medicare.db` if it is big, and do NOT push your key file.
2. Go to share.streamlit.io, sign in with GitHub.
3. Choose your repo, choose `app.py`, click Deploy.
4. In the Streamlit settings, add your key as a secret:
   ```
   OPENAI_API_KEY = "sk-..."
   ```
5. Open the live link. Try 3 questions there.
6. If the database is too big for the website, use a small 10,000-row sample for the live demo, and write that clearly in the README.

## Step 14 — Finish the GitHub page
Update the main README with:
- What the app does, in 3 lines
- The live demo link
- 3 example questions
- 2 screenshots
- Your test score, after testing
- A short part called "How AI was used" — what AI made, what you checked yourself
- Limitations — $0 paid is a proxy, not a confirmed denial

## Step 15 — Resume, only at the end
Only after the app works and is tested, update your resume project bullet.
Do not write about it in the resume before it works.

## If you get stuck
- App will not start: run `pip install -r requirements.txt` again, and check you are in the project folder.
- OpenAI error: check your key is set, and you have money / credit in your OpenAI account.
- Wrong numbers: check the SQL first. Do not change the expected answer to match a wrong answer.
- Website deploy fails: check the database size first, and check the secret is set in Streamlit Cloud, not in your code.
