import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise SystemExit("No key found. Add OPENAI_API_KEY=your-key to .env and save the file.")

model = ChatOpenAI(model="gpt-6-luna")

response = model.invoke("What is a chat model? Answer in two sentences.")

print(response.text)
