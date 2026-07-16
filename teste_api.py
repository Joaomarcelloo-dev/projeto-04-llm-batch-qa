import os
from dotenv import load_dotenv
from google import genai

load_dotenv()  # carrega o .env
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

resposta = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Responda em 1 frase: o que é Python?"
)
print(resposta.text)
