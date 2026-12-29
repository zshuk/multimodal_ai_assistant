
import base64
from openai import OpenAI

client = OpenAI(
    base_url="http://100.104.121.46:11434/v1",
    api_key="ollama",
    timeout=120
)

with open("data/image.jpg", "rb") as file:
    image = base64.b64encode(file.read()).decode("utf-8")

response = client.chat.completions.create(
    model="qwen3.5:9b",
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": "Подробно опиши изображение на русском языке."
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{image}"
                    }
                }
            ]
        }
    ],
    max_tokens=10000
)

print(response.choices[0].message.content)
