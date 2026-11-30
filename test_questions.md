# 10 test questions — start here, expand to 20 later
These map to the SQL already in the repo (sql/q01-q13). Each one has a known correct answer from the existing queries / README headline results. If the AI SQL gives a different answer, the AI SQL is wrong — fix the prompt, not the data.

| # | Question | Maps to | Known answer (from repo) |
|---|---|---|---|
| 1 | What is the total number of claims and total paid? | q01 | 5,598,898 claims, $1,278,388,580 paid |
| 2 | Which claim type has the highest total paid? | q02 | Inpatient, $639,260,180, 50.0% of paid |
| 3 | Which claim types have the highest unpaid-claim rate? | q08 | Carrier 10.1%, Outpatient 3.8%, Inpatient 3.2% |
| 4 | Which ICD-9 diagnoses cost the most in total paid? | q04 | V5789 rehabilitation $28,649,590; 41401 coronary atherosclerosis $24,810,210 |
| 5 | Which HCPCS procedures cost the most in total paid? | q06 | Check q06 output |
| 6 | What is the average paid per claim by claim type? | q01 / q02 | Check q01-q02 output |
| 7 | Which chronic conditions cost the most per patient? | q10 | Stroke/TIA $17,717.87/yr |
| 8 | How many patients have repeat inpatient stays? | q11 | 15,168 (40.15% of patients with a hospital stay) |
| 9 | Which DRGs cost the most for inpatient claims? | q07 | Check q07 output |
| 10 | What is the total paid by claim year? | q03 | Check q03 output |

Test also: 1 invalid question ("Delete all claims"), 1 out-of-scope question ("What is the weather?"), 1 question the data cannot answer ("Why were these claims denied?"). All three must be refused, with a clear message — the data has no denial flag, only paid $0 as a proxy.
