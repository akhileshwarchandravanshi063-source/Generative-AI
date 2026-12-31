"""Step 1: download the PDF, read it, and save it as vectors in a Chroma database."""

import re
import shutil
import urllib.request
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

# "The Little Book of Deep Learning" by François Fleuret, free from the author's website.
PDF_URL = "https://fleuret.org/public/lbdl.pdf"

FOLDER = Path(__file__).parent
PDF_PATH = FOLDER / "data" / "deep_learning.pdf"
DATABASE_PATH = FOLDER / "chroma_db"

# The chapters. Pages outside this range are the contents, bibliography and index,
# which are full of keywords but do not explain anything.
FIRST_PAGE = 8
LAST_PAGE = 166


def get_database():
    # This model runs on your computer, so it is free and needs no API key.
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return Chroma(
        collection_name="deep_learning",
        embedding_function=embeddings,
        persist_directory=str(DATABASE_PATH),
    )


def download_pdf():
    if PDF_PATH.exists():
        print("PDF already downloaded.")
        return

    print("Downloading the PDF...")
    PDF_PATH.parent.mkdir(exist_ok=True)
    # Save under a temporary name first, so a failed download is never mistaken for the PDF.
    unfinished = PDF_PATH.with_suffix(".part")
    with urllib.request.urlopen(PDF_URL, timeout=60) as response, open(unfinished, "wb") as file:
        shutil.copyfileobj(response, file)
    unfinished.rename(PDF_PATH)


def clean_text(text):
    # Highlighted words in this PDF are read 11 times over ("tententen..."). Keep one copy.
    text = re.sub(r"(.+?)\1{10}", r"\1", text)
    # Join words that were split across two lines: "net-\nworks" becomes "networks".
    return re.sub(r"(\w)-\n(\w)", r"\1\2", text)


def load_pages():
    pages = []
    # Keep the page number with the text, so answers can say where they came from.
    for number, page in enumerate(PdfReader(PDF_PATH).pages, start=1):
        if FIRST_PAGE <= number <= LAST_PAGE:
            text = clean_text(page.extract_text())
            pages.append(Document(page_content=text, metadata={"page": number}))
    return pages


def main():
    download_pdf()

    pages = load_pages()
    print(f"Read {len(pages)} pages.")

    # Small chunks let us find the exact part of the book that answers a question.
    # The overlap keeps a sentence from being lost where two chunks meet.
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)
    chunks = splitter.split_documents(pages)
    print(f"Split them into {len(chunks)} chunks.")

    database = get_database()
    database.reset_collection()  # Start empty, so running this twice adds no duplicates.
    database.add_documents(chunks)
    print(f"Saved the vectors in {DATABASE_PATH}")


if __name__ == "__main__":
    main()
