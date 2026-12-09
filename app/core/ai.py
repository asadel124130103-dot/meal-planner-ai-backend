import os

from dotenv import load_dotenv
from google import genai

load_dotenv()


def generate_ai_response(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY belum ditemukan di .env")

    client = genai.Client(
    api_key=api_key
)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    if not response.text:
        raise ValueError("AI tidak menghasilkan respons")

    return response.text
