# Summary

**Task:** turn my mini project README and test log into a short summary for my mentor.

**Prompt**
```
Summarise the project below for a mentor who has 1 minute.
- 5 bullet points max
- one bullet for what it does, one for how AI is used, one for testing,
  one for responsible AI, one for the main limit
- use only facts from the text, no new claims

<pasted: Mini Project/README.md and Mini Project/test-log.md>
```

**Output**
- **What it does:** a Streamlit app that ranks 40 synthetic candidate profiles against a job description and shortlists those above a chosen match score.
- **How AI is used:** Pandas first filters by degree and experience. Then Gemini scores each remaining candidate from 0 to 100, with matched skills, missing skills and a two-line reason.
- **Testing:** 4 logged manual tests (Java Spring Boot, score stability, Data Analyst, Python Developer). The same job description gave the same top scores on two runs. An automated test runs the app with a fake AI client.
- **Responsible AI:** names, age, gender and photos are blocked at upload, and the prompt tells the model to ignore personal attributes. Scores are decision support only, and a human makes the final hiring decision.
- **Main limit:** scores depend on how the job description is written. A vague description gives lower and less useful scores.

**What I checked:** the candidate count (40 rows in `data/candidates.csv`), the number of tests (the log has Tests 2-5, so 4), and that the stability claim matches Test 3 (same scores, 90 and 85, on both runs).
