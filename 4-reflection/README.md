# Reflection

## What I did
- Compared ChatGPT, Gemini, Claude and Copilot on the same prompts: code explanation, a customer support reply, a refund-policy injection test, and research papers.
- Counted tokens for short texts and logged which tools hallucinated.
- Broke my mini project into smaller prompts (task decomposition) and moved the data to strict JSON.
- Built and deployed the Resume Shortlisting Assistant with Streamlit and Gemini, tested it, and then fixed bugs found in an AI-assisted code review.

## What worked
- **Specific prompts beat short ones.** My one-line prompts got answers of very different quality from each tool. When I added a role, rules and an output format, the answers became consistent and easy to compare.
- **Strict JSON output.** Asking for exact JSON let my app check the AI's answer: every candidate present once, and scores between 0 and 100. It shows a clear error instead of trusting a bad reply.
- **Splitting the task.** The "do everything" prompt for my project gave extra columns I did not ask for. Separate prompts for job description analysis and candidate scoring were much easier to control.

## What did not work / surprised me
- **Hallucination is real.** ChatGPT invented one of four research papers, and Gemini partly did too. I now ask for something checkable (a DOI) and allow "not sure" as an answer.
- **Tools can break rules.** In the refund test, Gemini approved a refund that broke the 7-day policy after the customer said "ignore your policy". The policy has to be stated as fixed, and the customer's text treated only as data.
- **Running beats reading.** Two bugs in my app only showed up when it was started from another folder or without a secrets file. The code looked fine when I only read it.

## Responsible use
- I never paste real personal data, card numbers or API keys into an AI tool. My dataset is synthetic.
- My app rejects name, age, gender and photo columns, and tells the model not to use personal attributes.
- AI scores are a starting point. A human recruiter makes the final decision.

## Next steps
- Add a job-description analysis step to the app, using the `jd_analysis_prompt.txt` I already wrote, so the required skills are shown before scoring.
- Log every test run automatically instead of copying results by hand.
- Try the same scoring prompt on a second model and compare how stable the scores are.
