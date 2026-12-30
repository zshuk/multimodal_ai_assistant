from openai import OpenAI

client = OpenAI(
    base_url = "http://ml:11434/v1",
    api_key="ollama"
)

MODEL = "qwen3.5:9b"
SYSTEM = "Ты полезный AI-ассистент, и даешь очень краткие ответы"



response = client.responses.create(
    model = MODEL,
    instructions= SYSTEM,
    input=[
        {
            "role": "user",
            "content": "Кто ты такой?"
        }
    ],
    max_output_tokens=2000
)

print(response.output_text)