# Generative AI Portfolio - 44111528

**Name:** poojasvraj
**Course:** Generative AI
**Allotted mini project:** AI-12 Resume Shortlisting Assistant

## Skills
- Prompt engineering: roles, constraints, output formats, task decomposition, before/after testing
- Comparing AI tools: ChatGPT, Gemini, Claude, Copilot
- Spotting hallucinations and defending against prompt injection
- Python, Pandas, Streamlit
- Groq API and Google Gemini API with strict JSON output
- Testing AI apps with a fake model client (pytest + Streamlit AppTest)
- Git and GitHub, deploying on Streamlit Community Cloud
- Also: Java and Spring Boot, React ([Java-FSD-Exercise](https://github.com/poojasvraj/Java-FSD-Exercise))

## Portfolio

| # | Section | Where |
|---|---------|-------|
| 1 | Prompt templates: 5 prompts, before/after, scores | [1-prompt-template(05-12-2026)](1-prompt-template(05-12-2026)/README.md) |
| 2 | AI coding: code + bugs found and fixed | [2-ai-coding](2-ai-coding/README.md) |
| 3 | Productivity: summary, email, slide outline | [3-productivity](3-productivity/README.md) |
| 4 | Mini project: AI-12 Resume Shortlisting Assistant | [Mini Project](Mini%20Project/README.md) |
| 5 | Reflection | [4-reflection](4-reflection/README.md) |

## Mini project quick start

**Live app:** https://ai-resume-shortlisting-assistant-kwnflruck2cyjpmhm963my.streamlit.app/

The app opens on the AI Shortlisting page. Enter a job description and click the **Analyze Candidates** button. The live link still runs the earlier Gemini version; the code in `Mini Project` uses Groq, as the assignment asks.

Run it locally:

```
cd "Mini Project"
pip install -r requirements.txt
cp .env.example .env          # then put your Groq key in .env
streamlit run app.py
```

Test without an API key (uses a fake Groq client):

```
pip install pytest
pytest
```
