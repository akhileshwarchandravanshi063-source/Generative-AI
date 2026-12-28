import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise SystemExit("No key found. Add GOOGLE_API_KEY=your-key to .env and save the file.")

model = ChatGoogleGenerativeAI(model="gemini-3.8-flash", timeout=30, max_retries=2)

response = model.invoke("What is a chat model? Answer in two sentences.")

print(response.text)
