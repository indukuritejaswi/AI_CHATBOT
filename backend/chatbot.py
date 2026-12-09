import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

def get_response(user_message):
    model = "openai/gpt-oss-20b"

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": user_message}
        ]
    )

    return response.choices[0].message.content
