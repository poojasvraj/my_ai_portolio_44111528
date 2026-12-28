# Test Log

## A. Automated checks (Groq version, fake Groq client)

Run on 28 Dec 2026 with `pytest`: **19 passed, 0 failed**. The fake client returns fixed answers, so these check the app's own logic, not the quality of the model's scores.

| # | Test input | Expected | Result |
|---|------------|----------|--------|
| 1 | Sample CSV | Loads, 40+ rows, `CAND014` and `CAND041` have identical profiles | Pass |
| 2 | CSV with a `name`, `gender`, `age` or `photo` column (4 checks) | File refused with a clear message | Pass |
| 3 | CSV without `skills`, an empty file, a 10-row file | Clear error for each | Pass |
| 4 | Filter: 3+ years and MCA | Pandas returns only matching rows | Pass |
| 5 | All 41 candidates | Sent in batches of 10, only the needed columns, no degree | Pass |
| 6 | AI answers with broken JSON, nothing, or an empty list | Clear error, no crash | Pass |
| 7 | Groq returns HTTP 401, 404, 429 or 400 (4 checks) | Clear message for each | Pass |
| 8 | AI returns a wrong candidate ID, or a score of 150 | Answer rejected | Pass |
| 9 | Scores 50, 90, 70 with a 70 minimum | Ranked 90, 70, 50; two shortlisted | Pass |
| 10 | Open the app | Starts on the AI page with the Analyze button | Pass |
| 11 | "Java Spring Boot developer", 2+ years | Shortlist with score, matched skills, justification and comparison | Pass |
| 12 | "We want a hard-working team player." and the AI finds no skills | Warning shown, nobody scored | Pass |
| 13 | No API key | "GROQ_API_KEY not set" message | Pass |

### A test problem that was fixed
An outside check of this project reported "0 passed, 0 failed, 1 errors". Cause: `test_gemini.py` was a key-check script, but pytest treats every `test_*.py` file as tests. It stopped at import when there was no key, and that ended the whole run. It is now `check_groq.py`, which pytest ignores.

## B. Runs with a real model (earlier Gemini version)

### Test 2 – Java Spring Boot Developer

Job Description: Java Spring Boot Developer

Minimum Experience: 0 years
Minimum Match Score: 70%

Results:
- CAND014 – 90%
- CAND037 – 85%
- CAND004 – 60%
- CAND024 – 60%

Shortlisted Candidates:
- CAND014
- CAND037

Status: Passed – The application generated a ranked list
based on the Java Spring Boot job description.
### Test 3 – Score Stability Test

Job Role: Java Spring Boot Developer

First Run:
- CAND014 – 90%
- CAND037 – 85%

Second Run:
- CAND014 – 90%
- CAND037 – 85%

Observation:
Both runs generated the same top two candidates with identical scores.

Status: Passed – Consistent scores were observed across both runs.

### Test 4 – Data Analyst

Job Role: Data Analyst

Minimum Experience: 0 years

Minimum Match Score: 70%

Results:

- CAND028 – 90%
- CAND032 – 90%
- CAND022 – 85%
- CAND018 – 80%
- CAND001 – 75%
- CAND036 – 75%
- CAND012 – 70%
- CAND008 – 70%

Shortlisted Candidates: 8

Status: Passed – The application generated a ranked list of 40 candidates and shortlisted 8 candidates based on the Data Analyst job description.
### Test 5 – Python Developer

Job Role: Python Developer

Minimum Experience: 0 years

Minimum Match Score: 70%

Results:

- CAND006 – 85%
- CAND030 – 80%
- CAND018 – 75%
- CAND001 – 65%
- CAND034 – 65%
- CAND032 – 65%
- CAND003 – 60%

Shortlisted Candidates:

- CAND006
- CAND030
- CAND018

Status: Passed – The application analyzed 40 candidates and shortlisted 3 candidates based on the Python Developer job description.

### Test 6 – Python Developer with a filter (live app, 28 Dec 2026)

Job Description: Python Developer. Must have Python and SQL. Django is a plus.

Minimum Experience: 4 years

Minimum Match Score: 70%

Results: 10 candidates analyzed, 3 shortlisted

- CAND013 – 90%
- CAND039 – 85%
- CAND035 – 85%
- CAND027 – 60%
- CAND015 – 50%
- CAND031 – 30%
- CAND020 – 25%
- CAND004 – 25%
- CAND007 – 20%
- CAND024 – 20%

Status: Passed – only candidates with 4+ years were scored, and the ranking matches the scores.

## C. Runs with real Groq (not done yet)

These need a Groq API key. Nothing below has been run, so there are no results to report.

- Job descriptions for different roles
- A job description with no clear skills
- The identical profiles `CAND014` and `CAND041`: do they get the same score?
- The same candidate scored twice: is the score stable?
- One prompt change, re-tested, with an honest note on whether it helped
