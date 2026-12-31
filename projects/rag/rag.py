"""Step 2: find the parts of the PDF that match a question, and answer from them."""

from functools import cache

from create_database import get_database
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

load_dotenv()

CHUNKS_TO_FIND = 5

PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You answer questions about a deep learning book. Use only the context below."
        " If the context does not contain the answer, say"
        " \"I could not find that in the PDF.\" and do not answer from your own knowledge."
        " Explain simply, and mention the page numbers you used, like (page 12)."
        "\n\nContext:\n{context}",
    ),
    ("human", "{question}"),
])


# @cache keeps the database and model in memory, so they are only loaded once.
@cache
def open_database():
    return get_database()


@cache
def get_model():
    groq = ChatGroq(model="openai/gpt-oss-20b", temperature=0, timeout=30, max_retries=1)
    gemini = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", timeout=30, max_retries=2)
    # If Groq fails or reaches its limit, Gemini answers instead.
    return groq.with_fallbacks([gemini])


def retrieve(question):
    # The question becomes a vector too, and Chroma returns the chunks closest to it.
    return open_database().similarity_search(question, k=CHUNKS_TO_FIND)


def stream_answer(question, chunks):
    context = "\n\n".join(f"[Page {c.metadata['page']}]\n{c.page_content}" for c in chunks)
    chain = PROMPT | get_model()
    for piece in chain.stream({"context": context, "question": question}):
        yield piece.text
