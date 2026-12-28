import os

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

load_dotenv()

if not os.getenv("ANTHROPIC_API_KEY"):
    raise SystemExit("No key found. Add ANTHROPIC_API_KEY=your-key to .env and save the file.")

model = ChatAnthropic(model="claude-opus-5-6")

response = model.invoke("What is a chat model? Answer in two sentences.")

print(response.text)
