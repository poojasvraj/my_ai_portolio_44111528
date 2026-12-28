# Prompts

The app uses two prompts. Both are sent as the system message, with temperature 0 and Groq's JSON mode.

## 1. `jd_analysis_prompt.txt`
- **Input:** the job description text.
- **Output:** `{"job_title", "must_have_skills", "nice_to_have_skills"}`
- **Why these rules:** "do not infer requirements" stops the model adding skills the recruiter never asked for. "Return empty lists" gives the app a clear signal for a job description with no skills, so it can stop and ask for them.

## 2. `candidate_scoring_prompt.txt`
- **Input:** the job description, the extracted skills, and up to 10 candidates with `candidate_id`, `experience_years`, `skills`, `projects` and `certifications`.
- **Output:** `{"results": [{"candidate_id", "match_score", "matched_skills", "missing_skills", "justification"}]}`
- **Why these rules:** the four allowed criteria and the "do not consider" list keep the scoring fair. The fixed JSON shape lets the app check that every candidate appears once.
