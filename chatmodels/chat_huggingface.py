import os

from dotenv import load_dotenv
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint

load_dotenv()

if not os.getenv("HF_TOKEN"):
    raise SystemExit("No key found. Add HF_TOKEN=your-key to .env and save the file.")

llm = HuggingFaceEndpoint(repo_id="openai/gpt-oss-20b", task="text-generation")
model = ChatHuggingFace(llm=llm)

response = model.invoke("What is a chat model? Answer in two sentences.")

print(response.text)
