import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

import shortlister as sl

load_dotenv(sl.BASE_DIR / ".env")

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Resume Shortlist Assistance",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Resume Shortlist Assistance")
st.caption("AI-Powered Candidate Screening and Shortlisting System · Groq")


def get_api_key():
    # Streamlit Cloud uses app Secrets, a local run uses .env
    try:
        key = st.secrets.get("GROQ_API_KEY")
    except Exception:
        key = None
    return key or os.environ.get("GROQ_API_KEY")


def join(items):
    return ", ".join(items) if items else "-"


# ---------------- DATASET ----------------

st.subheader("Upload Candidate Dataset")

uploaded_file = st.file_uploader(
    "Upload candidate CSV file (default: data/candidates.csv)",
    type=["csv"]
)

try:
    candidates = sl.load_candidates(uploaded_file if uploaded_file is not None else sl.DATA_FILE)
except sl.DataError as e:
    st.error(str(e))
    st.stop()

st.success(f"Candidate dataset validated successfully! Total candidates: {len(candidates)}")

with st.expander("Preview dataset"):
    st.dataframe(candidates, width="stretch")


# ---------------- SIDEBAR NAVIGATION ----------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Page",
    [
        "AI Shortlisting",
        "Dashboard",
        "Candidate Dataset",
        "About"
    ]
)


# ---------------- AI SHORTLISTING ----------------

if page == "AI Shortlisting":

    st.subheader("AI-Based Candidate Shortlisting")

    job_description = st.text_area(
        "Enter Job Description",
        placeholder="Enter job role, required skills, qualifications and experience...",
        height=200
    )

    col1, col2 = st.columns(2)

    threshold = col1.slider(
        "Minimum Match Score for Shortlisting",
        min_value=0,
        max_value=100,
        value=70
    )

    min_experience = col2.number_input(
        "Minimum Required Experience (Years)",
        min_value=0,
        max_value=50,
        value=0
    )

    available_degrees = sorted(candidates["degree"].unique().tolist())

    selected_degrees = st.multiselect(
        "Select Eligible Degrees",
        options=available_degrees,
        default=available_degrees
    )

    if st.button("Analyze Candidates with Groq AI", type="primary"):

        st.session_state.pop("analysis", None)

        if not job_description.strip():
            st.warning("Please enter a job description.")

        elif not selected_degrees:
            st.warning("Please select at least one eligible degree.")

        else:
            filtered = sl.apply_filters(candidates, min_experience, selected_degrees)

            if filtered.empty:
                st.warning("No candidates meet the selected experience and degree filters.")

            else:
                try:
                    client = sl.make_client(get_api_key())

                    with st.spinner("Reading the job description..."):
                        jd_skills = sl.analyze_jd(client, job_description)

                    if not jd_skills["must_have_skills"] and not jd_skills["nice_to_have_skills"]:
                        st.session_state["analysis"] = {"jd_skills": jd_skills, "results": None}

                    else:
                        with st.spinner(f"Groq is scoring {len(filtered)} candidates..."):
                            results = sl.score_candidates(client, job_description, jd_skills, filtered)

                        st.session_state["analysis"] = {
                            "jd_skills": jd_skills,
                            "results": sl.rank(results, threshold),
                            "filtered": filtered,
                            "threshold": threshold,
                        }

                except sl.AIError as e:
                    st.error(str(e))

    # ---------------- DISPLAY RESULTS ----------------

    analysis = st.session_state.get("analysis")

    if analysis:

        st.divider()

        jd_skills = analysis["jd_skills"]
        st.subheader("Skills Extracted from the Job Description")
        col1, col2 = st.columns(2)
        col1.markdown("**Must-have:** " + join(jd_skills["must_have_skills"]))
        col2.markdown("**Nice-to-have:** " + join(jd_skills["nice_to_have_skills"]))

        with st.expander("JD analysis (JSON)"):
            st.json(jd_skills)

        if analysis["results"] is None:
            st.warning(
                "No clear technical skills were found in this job description, so no "
                "candidates were scored. Add the required skills and try again."
            )

        else:
            results = analysis["results"]
            threshold = analysis["threshold"]
            shortlisted = results[results["status"] == "Shortlisted"]

            st.subheader("Candidate Ranking Results")

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Analyzed", len(results))
            col2.metric("Shortlisted", len(shortlisted))
            col3.metric("Average Score", f"{results['match_score'].mean():.1f}")
            col4.metric("Minimum Score", f"{threshold}%")

            st.markdown("**Ranked Shortlist**")

            if shortlisted.empty:
                st.info(f"No candidate reached {threshold}%. Lower the minimum score to see more.")
            else:
                st.dataframe(
                    shortlisted.assign(matched_skills=shortlisted["matched_skills"].apply(join))[
                        ["rank", "candidate_id", "match_score", "matched_skills", "justification"]
                    ],
                    width="stretch",
                    hide_index=True
                )

            with st.expander("All analyzed candidates"):
                st.dataframe(
                    results.assign(
                        matched_skills=results["matched_skills"].apply(join),
                        missing_skills=results["missing_skills"].apply(join),
                    ),
                    width="stretch",
                    hide_index=True
                )

            st.download_button(
                "Download Shortlisting Results",
                data=results.to_csv(index=False).encode("utf-8"),
                file_name="candidate_shortlisting_results.csv",
                mime="text/csv"
            )

            # ---------------- COMPARE TWO CANDIDATES ----------------

            st.divider()
            st.subheader("Compare Two Candidates")

            candidate_ids = results["candidate_id"].tolist()

            if len(candidate_ids) < 2:
                st.info("At least two analyzed candidates are needed for a comparison.")

            else:
                col1, col2 = st.columns(2)
                candidate_a = col1.selectbox("Select First Candidate", candidate_ids, key="candidate_a")
                candidate_b = col2.selectbox("Select Second Candidate", candidate_ids, index=1, key="candidate_b")

                if candidate_a == candidate_b:
                    st.info("Please select two different candidates.")

                else:
                    profiles = analysis["filtered"].set_index("candidate_id")

                    for col, cid in zip(st.columns(2), [candidate_a, candidate_b]):
                        row = results[results["candidate_id"] == cid].iloc[0]
                        profile = profiles.loc[cid]
                        with col:
                            st.markdown(f"### {cid}")
                            st.metric("Match Score", f"{row['match_score']}%")
                            st.write("**Status:**", row["status"])
                            st.write("**Experience:**", f"{profile['experience_years']:g} years")
                            st.write("**Skills:**", profile["skills"])
                            st.write("**Projects:**", profile["projects"])
                            st.write("**Certifications:**", profile["certifications"])
                            st.write("**Matched Skills:**", join(row["matched_skills"]))
                            st.write("**Missing Skills:**", join(row["missing_skills"]))
                            st.write("**Justification:**", row["justification"])

            st.warning(
                "AI scores are decision-support estimates, not hiring decisions. "
                "Recruiters must verify candidate information, and final hiring "
                "decisions stay with a human."
            )


# ---------------- DASHBOARD ----------------

elif page == "Dashboard":

    st.subheader("Dashboard Overview")

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Candidates", len(candidates))
    col2.metric("Average Experience", f"{candidates['experience_years'].mean():.1f} years")
    col3.metric("Degrees", candidates["degree"].nunique())

    st.divider()

    st.markdown("**Candidates by Degree**")
    st.dataframe(
        candidates["degree"].value_counts().rename_axis("degree").reset_index(name="candidates"),
        width="stretch",
        hide_index=True
    )

    st.info("Navigate to AI Shortlisting to analyze candidates.")


# ---------------- CANDIDATE DATASET ----------------

elif page == "Candidate Dataset":

    st.subheader("Complete Candidate Database")
    st.dataframe(candidates, width="stretch")
    st.write("Total Records:", len(candidates))


# ---------------- ABOUT ----------------

elif page == "About":

    st.subheader("About the Project")

    st.write(f"""
    Resume Shortlist Assistance ranks candidate profiles against a job description
    and explains each match. The LLM is called only through the Groq API
    (model: {sl.MODEL_NAME}).

    Workflow:

    1. Upload and validate the candidate CSV (personal columns are refused).
    2. Filter by minimum experience and degree with pandas.
    3. Groq extracts must-have and nice-to-have skills from the job description as JSON.
    4. Groq scores each remaining candidate from 0 to 100 with matched and missing skills
       and a two-line justification, in batches of {sl.BATCH_SIZE}.
    5. Ranking, counts and averages are computed with pandas.

    Scoring uses only skills, experience, projects and certifications.
    Final recruitment decisions must be made by humans.
    """)


# ---------------- FOOTER ----------------

st.divider()

st.caption("Resume Shortlist Assistance | Powered by Groq")
