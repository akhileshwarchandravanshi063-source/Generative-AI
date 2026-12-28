import os

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from sklearn.metrics.pairwise import cosine_similarity

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise SystemExit("No key found. Add OPENAI_API_KEY=your-key to .env and save the file.")

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

documents = [
    "Delhi is the capital of India.",
    "Python is a popular programming language.",
    "Cricket is a sport played with a bat and ball.",
]
question = "Which language is used for coding?"

document_vectors = embeddings.embed_documents(documents)
question_vector = embeddings.embed_query(question)

print("Numbers in each vector:", len(question_vector))
print("First 5 numbers:", question_vector[:5])

# A higher score means the meaning is closer to the question.
scores = cosine_similarity([question_vector], document_vectors)[0]
for document, score in zip(documents, scores):
    print(f"{score:.3f}  {document}")
