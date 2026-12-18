# AI Coding - bugs found and fixed

The code is my mini project, the Resume Shortlisting Assistant (`../Mini Project/app.py`). I used an AI assistant (Claude) to review it and run it. Below are the bugs we found, the prompt I used, and the fixes.

Fix commits in the source repo:
- [513b93b](https://github.com/poojasvraj/AI-Resume-Shortlisting-Assistant/commit/513b93b): missing comma
- [8cb2cb1](https://github.com/poojasvraj/AI-Resume-Shortlisting-Assistant/commit/8cb2cb1): app fixes

**Prompt used**
```
Here is my Streamlit app (app.py) and a small Gemini test script (test_gemini.py).
Run both, tell me every error you hit with the exact line, explain the cause in
one or two lines, and give the smallest fix. Do not rewrite working code.
```

---

## Bug 1: `test_gemini.py` does not run at all

**Error**
```
  File "test_gemini.py", line 36
    model="gemini-3.5-flash-lite"
          ^^^^^^^^^^^^^^^^^^^^^^^
SyntaxError: invalid syntax. Perhaps you forgot a comma?
```

**Cause:** the comma between the two keyword arguments is missing.

**Before**
```python
response = client.models.generate_content(
    model="gemini-3.5-flash-lite"
    contents="Reply with: Gemini API test successful."
)
```

**After**
```python
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Reply with: Gemini API test successful."
)
```

---

## Bug 2: the app only works when started from its own folder

**Error:** run `streamlit run "Mini Project/app.py"` from the repo root and you get:
```
Default candidates.csv file not found.
```

**Cause:** `pd.read_csv("data/candidates.csv")` is relative to the folder you run the command from, not to the folder `app.py` is in.

**Before**
```python
candidates = pd.read_csv("data/candidates.csv")
```

**After**
```python
BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "data" / "candidates.csv"
...
candidates = pd.read_csv(DATA_FILE)
```

---

## Bug 3: the AI step fails on a machine without `.streamlit/secrets.toml`

**Cause:** `st.secrets["GEMINI_API_KEY"]` raises an error when there is no secrets file, so clicking the AI button only showed "Gemini analysis failed: ...". That happens on any machine except Streamlit Cloud, even if the key is set as an environment variable.

**After:** read the secret if it exists, otherwise use the `GEMINI_API_KEY` environment variable. If neither is set, show a clear message:
```python
def get_api_key():
    try:
        key = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        key = None
    return key or os.environ.get("GEMINI_API_KEY")
```

---

## Cleanup found in the same review

- `load_prompt()` and `PROMPT_DIR` were defined twice, and `from pathlib import Path` was imported twice. I kept one of each.
- The AI page was third in the sidebar, under a 40-row table, so a new user had to hunt for the "Analyze Candidates with Gemini AI" button. Now it is the first page and the table only shows on the "Candidate Dataset" page.

## How I checked the fixes

I added `test_app.py`, which runs the whole app with a fake Gemini client, so no API key is needed:

```
cd "Mini Project"
pip install -r requirements.txt pytest
pytest test_app.py
```
Result: `3 passed`
- the app loads and opens on the AI page
- a 3+ years filter sends exactly 17 candidates to the AI and shows the ranked results
- a missing key shows a clear "GEMINI_API_KEY not set" message

**What I learned:** the AI found Bug 1 instantly because Python's own error pointed at it. Bugs 2 and 3 only appeared when we ran the app in a different way (different folder, no secrets file). Running the code is what catches these, not just reading it.
