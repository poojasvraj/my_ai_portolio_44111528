# Slide Outline

**Task:** plan a 6-slide, 5-minute presentation of the mini project.

**Prompt**
```
Make a 6-slide outline for a 5-minute class presentation of my project.
For each slide: a title, 3 bullets max, and one line on what to show on screen.
Audience: classmates who know basic Python but not this project.

<pasted: Mini Project/README.md>
```

**Output**

**Slide 1: The problem**
- Recruiters read many resumes for one role.
- Early screening is slow and inconsistent.
- Show: one job description next to a stack of 40 profiles.

**Slide 2: What I built**
- A Streamlit app: upload a CSV, enter a job description, get a ranked shortlist.
- Built with Python, Pandas, Streamlit and the Groq API.
- Show: the app home page (the AI Shortlisting page).

**Slide 3: How it works**
- Step 1: Pandas filters by degree and minimum experience.
- Step 2: Groq reads the required skills, then scores each candidate from 0 to 100.
- Step 3: the app checks the JSON, ranks candidates and marks who is shortlisted.
- Show: a simple flow diagram of these three steps.

**Slide 4: Live demo**
- Paste a "Python Developer" job description, set the minimum score to 70, click Analyze.
- Read one justification in the shortlist, then compare two candidates.
- Show: the live app.

**Slide 5: Testing and prompt improvement**
- 19 automated checks, plus 5 logged runs with a real model (earlier Gemini version).
- The first prompt tried to do everything at once. The final prompt uses fixed criteria and strict JSON.
- Show: the before/after prompt and the test-log table.

**Slide 6: Responsible AI and limits**
- Personal columns (name, age, gender, photo) are rejected at upload.
- Scores are decision support only, and a human makes the final hiring decision.
- Limit: a job description with no clear skills cannot be scored.
- Show: the warning message the app displays under the results.

**What I checked:** the demo steps match the current app (the AI page opens first, and there is a 70% default threshold and a compare section). The test count matches the test log.
