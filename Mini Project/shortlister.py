"""Data handling and Groq calls for the Resume Shortlisting Assistant.

app.py is only the Streamlit UI; everything here can be run and tested without it.
"""
import json
import os
from pathlib import Path

import pandas as pd
import groq

BASE_DIR = Path(__file__).parent
PROMPT_DIR = BASE_DIR / "prompts"
DATA_FILE = BASE_DIR / "data" / "candidates.csv"

MODEL_NAME = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
BATCH_SIZE = 10  # keeps each prompt small instead of pasting every row at once
MIN_ROWS = 40

REQUIRED_COLUMNS = [
    "candidate_id",
    "degree",
    "experience_years",
    "skills",
    "projects",
    "certifications",
]
FORBIDDEN_COLUMNS = ["name", "full_name", "gender", "age", "photo", "image", "dob"]

# the only columns the scoring prompt needs (degree is already a hard filter)
SCORING_COLUMNS = ["candidate_id", "experience_years", "skills", "projects", "certifications"]


class DataError(Exception):
    """Bad or unusable CSV. The message is shown to the user as is."""


class AIError(Exception):
    """Groq call failed or returned unusable output. The message is shown to the user."""


# ---------------- DATA ----------------

def load_prompt(filename):
    return (PROMPT_DIR / filename).read_text(encoding="utf-8")


def load_candidates(source=DATA_FILE):
    """Read and validate the candidate CSV. source is a path or an uploaded file."""
    if hasattr(source, "seek"):
        source.seek(0)  # Streamlit reruns reuse the same uploaded file object
    try:
        df = pd.read_csv(source)
    except pd.errors.EmptyDataError:
        raise DataError("The CSV file is empty.")
    except pd.errors.ParserError:
        raise DataError("Invalid CSV format.")
    except FileNotFoundError:
        raise DataError("Default data/candidates.csv file not found.")

    if df.empty:
        raise DataError("The CSV file has a header but no candidate rows.")

    df.columns = [str(c).strip().lower() for c in df.columns]

    forbidden = [c for c in df.columns if c in FORBIDDEN_COLUMNS]
    if forbidden:
        raise DataError(
            f"CSV contains personal columns {forbidden}. Remove names, gender, age "
            "and photos before uploading."
        )

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise DataError(f"Missing required columns: {missing}")

    df["candidate_id"] = df["candidate_id"].astype(str).str.strip()
    if df["candidate_id"].isin(["", "nan"]).any():
        raise DataError("Candidate IDs cannot be empty.")
    if df["candidate_id"].duplicated().any():
        raise DataError("Duplicate candidate IDs found.")

    df["experience_years"] = pd.to_numeric(df["experience_years"], errors="coerce")
    if df["experience_years"].isna().any() or (df["experience_years"] < 0).any():
        raise DataError("experience_years must be a number of 0 or more in every row.")

    if len(df) < MIN_ROWS:
        raise DataError(f"Dataset must contain at least {MIN_ROWS} candidates (found {len(df)}).")

    text_cols = ["degree", "skills", "projects", "certifications"]
    df[text_cols] = df[text_cols].fillna("None").astype(str)
    return df


def apply_filters(df, min_experience, degrees):
    """Hard filters done with pandas before any AI call."""
    return df[(df["experience_years"] >= min_experience) & (df["degree"].isin(degrees))].copy()


# ---------------- GROQ ----------------

def make_client(api_key):
    if not api_key:
        raise AIError(
            "GROQ_API_KEY not set. Add it to .streamlit/secrets.toml or .env."
        )
    # the SDK waits and retries on rate limits (free tier: 8K tokens a minute), timeouts and 5xx
    return groq.Groq(api_key=api_key, max_retries=5)


def call_json(client, system_prompt, user_content):
    """One chat call that must return a JSON object."""
    # gpt-oss is a reasoning model: low effort keeps a full run inside the free-tier limit
    extra = {"reasoning_effort": "low"} if "gpt-oss" in MODEL_NAME else {}
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0,  # same input -> same score as far as the model allows
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            **extra,
        )
    except groq.AuthenticationError:
        raise AIError("Groq rejected the API key. Check GROQ_API_KEY.")
    except groq.NotFoundError:
        raise AIError(f"Groq model '{MODEL_NAME}' was not found. Set GROQ_MODEL to an available model.")
    except (groq.RateLimitError, groq.APIConnectionError, groq.InternalServerError) as e:
        raise AIError(f"Groq is unavailable right now ({type(e).__name__}). Please try again in a minute.")
    except groq.APIError as e:
        raise AIError(f"Groq API error: {e}")

    text = (response.choices[0].message.content or "").strip()
    if not text:
        raise AIError("Groq returned an empty answer.")
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise AIError("Groq returned invalid JSON. Please run the analysis again.")
    if not isinstance(data, dict):
        raise AIError("Groq returned JSON in an unexpected shape.")
    return data


def _str_list(value):
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    return []


def analyze_jd(client, job_description):
    """Extract must-have and nice-to-have skills from the JD."""
    data = call_json(client, load_prompt("jd_analysis_prompt.txt"), job_description.strip())
    return {
        "job_title": str(data.get("job_title") or ""),
        "must_have_skills": _str_list(data.get("must_have_skills")),
        "nice_to_have_skills": _str_list(data.get("nice_to_have_skills")),
    }


def score_candidates(client, job_description, jd_skills, candidates, prompt_file="candidate_scoring_prompt.txt"):
    """Score the filtered candidates in small batches. Returns a DataFrame, one row per candidate."""
    system_prompt = load_prompt(prompt_file)
    rows = []
    records = candidates[SCORING_COLUMNS].to_dict(orient="records")

    for start in range(0, len(records), BATCH_SIZE):
        batch = records[start:start + BATCH_SIZE]
        user_content = (
            f"JOB DESCRIPTION:\n{job_description.strip()}\n\n"
            f"JD SKILLS (JSON):\n{json.dumps(jd_skills)}\n\n"
            f"CANDIDATES (JSON):\n{json.dumps(batch)}"
        )
        data = call_json(client, system_prompt, user_content)
        results = data.get("results")
        if not isinstance(results, list) or not results:
            raise AIError("Groq returned no candidate results.")

        sent = {r["candidate_id"] for r in batch}
        got = [str(r.get("candidate_id", "")) for r in results if isinstance(r, dict)]
        if sorted(got) != sorted(sent):
            raise AIError("Groq returned missing, extra or duplicate candidate IDs. Please run again.")
        rows.extend(results)

    df = pd.DataFrame(rows)
    df["candidate_id"] = df["candidate_id"].astype(str)
    df["match_score"] = pd.to_numeric(df.get("match_score"), errors="coerce")
    if df["match_score"].isna().any() or not df["match_score"].between(0, 100).all():
        raise AIError("Groq returned a match score that is not a number from 0 to 100.")
    df["match_score"] = df["match_score"].round().astype(int)
    for col in ["matched_skills", "missing_skills"]:
        df[col] = df.get(col, pd.Series([[]] * len(df))).apply(_str_list)
    df["justification"] = df.get("justification", pd.Series([""] * len(df))).fillna("").astype(str)
    return df[["candidate_id", "match_score", "matched_skills", "missing_skills", "justification"]]


def rank(results, threshold):
    """Ranking and shortlist status, all in pandas."""
    ranked = results.sort_values(["match_score", "candidate_id"], ascending=[False, True]).reset_index(drop=True)
    ranked.insert(0, "rank", range(1, len(ranked) + 1))
    ranked["status"] = ranked["match_score"].ge(threshold).map({True: "Shortlisted", False: "Not Shortlisted"})
    return ranked
