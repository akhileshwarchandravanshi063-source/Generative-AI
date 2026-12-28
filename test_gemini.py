import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise SystemExit("No key found. Paste your key after GOOGLE_API_KEY= in .env and save the file.")

model = ChatGoogleGenerativeAI(model="gemini-3.8-flash")
response = model.invoke("Explain generative AI in one sentence.")

print(response.text)
