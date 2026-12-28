"""Automated checks with a fake Groq client, so no API key is needed.

    pip install -r requirements.txt pytest
    pytest test_app.py

The real-model tests (scores, stability, prompt change) are in test-log.md.
"""
import io
import json
from types import SimpleNamespace
from unittest.mock import patch

import groq
import httpx
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import shortlister as sl


def reply(text):
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))])


class FakeCompletions:
    def __init__(self, jd_skills=None, raw=None):
        self.jd_skills = jd_skills or {"job_title": "Java Developer", "must_have_skills": ["Java", "Spring Boot"], "nice_to_have_skills": ["Docker"]}
        self.raw = raw
        self.calls = []

    def create(self, model, messages, **kwargs):
        user = messages[1]["content"]
        self.calls.append(user)
        if self.raw is not None:
            return reply(self.raw)
        if "CANDIDATES (JSON):" not in user:
            return reply(json.dumps(self.jd_skills))
        batch = json.loads(user.split("CANDIDATES (JSON):\n")[1])
        results = [
            {
                "candidate_id": c["candidate_id"],
                "match_score": 90 if "Java" in c["skills"] else 40,
                "matched_skills": ["Java"] if "Java" in c["skills"] else [],
                "missing_skills": ["Docker"],
                "justification": "Line one.\nLine two.",
            }
            for c in batch
        ]
        return reply(json.dumps({"results": results}))


def fake_client(**kwargs):
    completions = FakeCompletions(**kwargs)
    return SimpleNamespace(chat=SimpleNamespace(completions=completions)), completions


def csv_file(df):
    return io.StringIO(df.to_csv(index=False))


# ---------------- data handling ----------------

def test_sample_csv_is_valid_and_has_identical_profiles():
    df = sl.load_candidates()
    assert len(df) >= 40
    cols = ["degree", "experience_years", "skills", "projects", "certifications"]
    assert set(df[df.duplicated(cols, keep=False)]["candidate_id"]) == {"CAND014", "CAND041"}


@pytest.mark.parametrize("column", ["name", "gender", "age", "photo"])
def test_personal_columns_are_refused(column):
    df = sl.load_candidates().assign(**{column: "x"})
    with pytest.raises(sl.DataError, match="personal columns"):
        sl.load_candidates(csv_file(df))


def test_missing_column_empty_file_and_too_few_rows():
    df = sl.load_candidates()
    with pytest.raises(sl.DataError, match="Missing required columns"):
        sl.load_candidates(csv_file(df.drop(columns=["skills"])))
    with pytest.raises(sl.DataError, match="empty"):
        sl.load_candidates(io.StringIO(""))
    with pytest.raises(sl.DataError, match="at least 40"):
        sl.load_candidates(csv_file(df.head(10)))


def test_filters_are_pandas_only():
    df = sl.load_candidates()
    out = sl.apply_filters(df, 3, ["MCA"])
    assert len(out) > 0
    assert (out["experience_years"] >= 3).all() and (out["degree"] == "MCA").all()


# ---------------- AI calls ----------------

def test_batches_send_only_needed_columns():
    client, completions = fake_client()
    df = sl.load_candidates()
    results = sl.score_candidates(client, "Java dev", {"must_have_skills": ["Java"]}, df)
    assert len(results) == len(df)
    assert len(completions.calls) == -(-len(df) // sl.BATCH_SIZE)  # ceil
    first_batch = json.loads(completions.calls[0].split("CANDIDATES (JSON):\n")[1])
    assert len(first_batch) == sl.BATCH_SIZE
    assert set(first_batch[0]) == set(sl.SCORING_COLUMNS)


def test_invalid_json_and_empty_answer_give_clear_errors():
    df = sl.load_candidates().head(5)
    with pytest.raises(sl.AIError, match="invalid JSON"):
        sl.score_candidates(fake_client(raw="not json")[0], "jd", {}, df)
    with pytest.raises(sl.AIError, match="empty answer"):
        sl.score_candidates(fake_client(raw="")[0], "jd", {}, df)
    with pytest.raises(sl.AIError, match="no candidate results"):
        sl.score_candidates(fake_client(raw='{"results": []}')[0], "jd", {}, df)


@pytest.mark.parametrize("status, message", [(401, "rejected the API key"), (404, "was not found"), (429, "unavailable right now"), (400, "Groq API error")])
def test_groq_http_errors_give_clear_messages(status, message):
    transport = httpx.MockTransport(lambda request: httpx.Response(status, json={"error": {"message": "x"}}))
    client = groq.Groq(api_key="fake", max_retries=0, http_client=httpx.Client(transport=transport))
    with pytest.raises(sl.AIError, match=message):
        sl.analyze_jd(client, "Java developer")


def test_wrong_ids_and_bad_scores_are_rejected():
    df = sl.load_candidates().head(2)
    wrong = {"results": [{"candidate_id": "CAND999", "match_score": 50}, {"candidate_id": "CAND002", "match_score": 50}]}
    with pytest.raises(sl.AIError, match="candidate IDs"):
        sl.score_candidates(fake_client(raw=json.dumps(wrong))[0], "jd", {}, df)
    bad = {"results": [{"candidate_id": "CAND001", "match_score": 150}, {"candidate_id": "CAND002", "match_score": 50}]}
    with pytest.raises(sl.AIError, match="0 to 100"):
        sl.score_candidates(fake_client(raw=json.dumps(bad))[0], "jd", {}, df)


def test_rank_and_status():
    ranked = sl.rank(pd.DataFrame({"candidate_id": ["A", "B", "C"], "match_score": [50, 90, 70]}), 70)
    assert ranked["candidate_id"].tolist() == ["B", "C", "A"]
    assert ranked["status"].tolist() == ["Shortlisted", "Shortlisted", "Not Shortlisted"]


# ---------------- the Streamlit app ----------------

def run_app():
    at = AppTest.from_file("app.py", default_timeout=30)
    at.run()
    return at


def analyze(monkeypatch, jd, min_experience=0, **fake):
    monkeypatch.setenv("GROQ_API_KEY", "fake")
    client, _ = fake_client(**fake)
    with patch("groq.Groq", lambda **kwargs: client):
        at = run_app()
        at.text_area[0].input(jd)
        at.number_input[0].set_value(min_experience)
        at.button[0].click().run()
    return at


def test_app_opens_on_ai_page(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "fake")
    at = run_app()
    assert not at.exception
    assert at.sidebar.radio[0].value == "AI Shortlisting"
    assert at.button[0].label == "Analyze Candidates with Groq AI"


def test_full_flow_with_fake_groq(monkeypatch):
    at = analyze(monkeypatch, "Java Spring Boot developer", min_experience=2)
    assert not at.exception and not at.error, [e.value for e in at.error]
    expected = int((sl.load_candidates()["experience_years"] >= 2).sum())
    assert int(at.metric[0].value) == expected
    assert any("Spring Boot" in m.value for m in at.markdown)  # JD skills shown
    shortlist = next(d.value for d in at.dataframe if "justification" in d.value.columns)
    assert {"CAND014", "CAND041"} <= set(shortlist["candidate_id"])
    assert {"match_score", "matched_skills", "justification"} <= set(shortlist.columns)
    assert len(at.selectbox) == 2  # side-by-side comparison is shown


def test_jd_without_clear_skills(monkeypatch):
    at = analyze(monkeypatch, "We want a hard-working team player.",
                 jd_skills={"job_title": "", "must_have_skills": [], "nice_to_have_skills": []})
    assert any("No clear technical skills" in w.value for w in at.warning)
    assert not at.metric  # nothing was scored


def test_missing_key_shows_error(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with patch("dotenv.load_dotenv"):
        at = run_app()
        at.text_area[0].input("Java developer")
        at.button[0].click().run()
    assert any("GROQ_API_KEY not set" in e.value for e in at.error)
