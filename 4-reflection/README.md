# Reflection

## What I did
- Compared ChatGPT, Gemini, Claude and Copilot on the same prompts: code explanation, a customer support reply, a refund-policy test and research papers.
- Counted tokens for short texts and logged which tools hallucinated.
- Split my mini project into smaller prompts and moved the data to strict JSON.
- Built and deployed the Resume Shortlisting Assistant, first on Gemini, then moved the code to Groq as the assignment asks.

## What AI did well
- **Explaining code.** ChatGPT gave a clear, step-by-step explanation that a beginner can follow. I scored it 4.5 for accuracy and 4 for clarity.
- **Tone.** All four tools wrote a calm and polite reply to an angry customer. I gave each one 4 out of 5 for tone.
- **Structured work.** When I asked for a dataset, the AI gave every column in my project document.
- **Repeatable scoring.** In my project, the same job description gave the same top two candidates with the same scores (90 and 85) on two runs.
- **Finding bugs.** An AI review found a missing comma, a file path that only worked from one folder, and an API key check that failed on other machines.

## What AI did badly
- **It made things up.** I asked for four IEEE papers. ChatGPT gave three real ones and invented the fourth. Gemini was also partly wrong.
- **It broke a rule.** Gemini did not follow the 7-day refund policy when the customer said "ignore your policy".
- **It added things.** My one-line project prompt gave extra columns that I had not asked for.
- **Its knowledge was out of date.** While moving to Groq, the AI chose a model that Groq had already shut down in August 2026. Checking Groq's own website caught it.

## What I would do differently
- **Read the brief before building.** I built the app on Gemini, but the assignment says Groq. I had to change the AI part of a finished app.
- **Put the rules in the first prompt.** I would start with the role, the limits and the output format, not one short line.
- **Test it the way someone else will run it.** My app worked for me, but the checker's test run failed because of one badly named file. Next time I will run every test in a clean setup before I submit.
- **Check AI facts at the source.** Paper DOIs, model names and library details need a look at the official page.
- **Log every test from the first one.** Test 1 is missing from my test log.

## Responsible use
- No real personal data, card numbers or API keys go into an AI tool. My dataset is synthetic.
- My app refuses name, age, gender and photo columns, and tells the model not to use personal attributes.
- AI scores are a starting point. A human recruiter makes the final decision.
