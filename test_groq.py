import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

if not os.getenv("GROQ_API_KEY"):
    raise SystemExit("No key found. Paste your key after GROQ_API_KEY= in .env and save the file.")

model = ChatGroq(model="openai/gpt-oss-20b")
response = model.invoke("Explain generative AI in one sentence.")

print(response.text)
