# AI-12 Resume Shortlisting Assistant

Ranks candidate profiles against a job description and explains each match.
Built with Streamlit, the Groq API and Pandas.

## 1. Problem and dataset

Recruiters read many resumes for one role, and early screening is slow and inconsistent. In this app they paste a job description, upload candidate summaries and get a ranked, explained shortlist.

The dataset is `data/candidates.csv`: 41 synthetic candidates, made for this project. Columns: `candidate_id`, `degree`, `experience_years`, `skills` (semicolon-separated), `projects`, `certifications`. It has no names or other personal data. `CAND041` is a copy of `CAND014`, for the identical-profile test.

## 2. AI workflow and prompts

1. Upload a CSV (or use the sample). The app checks the columns and shows a clear error for a wrong or empty file.
2. Pandas filters by minimum experience and degree, before any AI call.
3. Groq extracts must-have and nice-to-have skills from the job description as JSON (`prompts/jd_analysis_prompt.txt`).
4. Groq scores each remaining candidate from 0 to 100, with matched skills, missing skills and a 2-line justification (`prompts/candidate_scoring_prompt.txt`). Candidates go in batches of 10, with only the columns the prompt needs.
5. The app checks the AI's answer: valid JSON, every candidate exactly once, scores from 0 to 100.
6. Pandas does the ranking, counts and averages. The app shows the shortlist and compares any 2 candidates side by side.

The prompts are explained in `prompts/prompts.md`.

## 3. Model

`openai/gpt-oss-120b` on Groq. To use another Groq model, set `GROQ_MODEL`.

## 4. How to run

```
pip install -r requirements.txt
cp .env.example .env          # then put your Groq key in .env
streamlit run app.py
```

The key is read from Streamlit Secrets or `.env`. It is never in the code, and `.env` is git-ignored. `python check_groq.py` checks that the key works.

## 5. Test results

```
pip install pytest
pytest
```

19 automated checks, all passing. They use a fake Groq client, so no key is needed. Inputs, results and the runs with a real model are in [test-log.md](test-log.md).

## 6. Improvement and re-test

Not done on Groq yet: it needs a real Groq key. The plan and the current status are in [test-log.md](test-log.md).

## 7. Responsible AI

- Scoring uses only skills, experience, projects and certifications.
- The app refuses files with name, gender, age or photo columns.
- Degree is only a filter the recruiter chooses. It is not sent to the AI.
- Scores are estimates to support a decision. **The final hiring decision stays with a human.**
- No real personal or confidential data is uploaded.

## 8. Live app

https://ai-resume-shortlisting-assistant-kwnflruck2cyjpmhm963my.streamlit.app/

The live link still runs the earlier Gemini version. It moves to this Groq version once `GROQ_API_KEY` is added to the app's Secrets.
