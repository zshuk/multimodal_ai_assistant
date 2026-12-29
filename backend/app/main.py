import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("AI_BASE_URL"),
    api_key=os.getenv("AI_API_KEY"),
    timeout=120
)

response = client.chat.completions.create(
    model=os.getenv("AI_MODEL"),
    messages=[
        {
            "role": "system",
            "content": "Ты полезный AI-ассистент."
        },
        {
            "role": "user",
            "content": "Объясни, что такое embeddings."
        }
    ],
    max_tokens=300
)

print(response.choices[0].message.content)