import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

if not os.getenv("GROQ_API_KEY"):
    raise SystemExit("No key found. Add GROQ_API_KEY=your-key to .env and save the file.")

model = ChatGroq(model="openai/gpt-oss-20b")

response = model.invoke("What is a chat model? Answer in two sentences.")

print(response.text)
