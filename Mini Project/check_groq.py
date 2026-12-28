"""Quick check that GROQ_API_KEY works: lists models and makes one tiny call.

    python check_groq.py
"""
import os

from dotenv import load_dotenv
import groq

import shortlister as sl

load_dotenv(sl.BASE_DIR / ".env")
client = groq.Groq(api_key=os.environ["GROQ_API_KEY"])

print("Models:", ", ".join(sorted(m.id for m in client.models.list().data)))
reply = client.chat.completions.create(
    model=sl.MODEL_NAME,
    messages=[{"role": "user", "content": "Reply with: Groq API test successful."}],
)
print(sl.MODEL_NAME, "->", reply.choices[0].message.content)
