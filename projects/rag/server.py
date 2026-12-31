"""Step 3: a small web server that connects the website in frontend/ to the RAG code."""

import json
import logging
from contextlib import asynccontextmanager
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from threading import Lock

import pypdfium2
import uvicorn
from create_database import DATABASE_PATH, PDF_PATH
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from rag import open_database, retrieve, stream_answer

FRONTEND = Path(__file__).parent / "frontend"
log = logging.getLogger("uvicorn.error")
pdf_lock = Lock()  # The PDF library can only draw one page at a time.


@asynccontextmanager
async def lifespan(app):
    open_database()  # Load the embedding model now, so the first question is quick.
    yield


app = FastAPI(title="Deep Learning PDF Chat", lifespan=lifespan)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


@app.post("/api/ask")
def ask(body: Question):
    # Send one JSON object per line: first the pages, then the answer piece by piece.
    def events():
        try:
            chunks = retrieve(body.question)
            pages = list(dict.fromkeys(c.metadata["page"] for c in chunks))
            yield json.dumps({"pages": pages}) + "\n"
            for text in stream_answer(body.question, chunks):
                yield json.dumps({"text": text}) + "\n"
            yield json.dumps({"done": True}) + "\n"
        except Exception:
            log.exception("Could not answer the question")
            yield json.dumps({"error": "The model could not answer. Try again in a minute."}) + "\n"

    return StreamingResponse(events(), media_type="application/x-ndjson")


@lru_cache
def page_count():
    with pdf_lock, pypdfium2.PdfDocument(PDF_PATH) as pdf:
        return len(pdf)


@lru_cache(maxsize=64)
def draw_page(number):
    with pdf_lock, pypdfium2.PdfDocument(PDF_PATH) as pdf:
        image = pdf[number - 1].render(scale=3).to_pil()
    file = BytesIO()
    image.save(file, "PNG")
    return file.getvalue()


@app.get("/api/book")
def book():
    return {"pages": page_count()}


@app.get("/api/pages/{number}.png")
def page_image(number: int):
    if not 1 <= number <= page_count():
        raise HTTPException(404, "The book has no such page.")
    return Response(draw_page(number), media_type="image/png")


# This must come last, because it answers every address not handled above.
app.mount("/", StaticFiles(directory=FRONTEND, html=True))


if __name__ == "__main__":
    if not DATABASE_PATH.exists() or not PDF_PATH.exists():
        raise SystemExit(
            "No vector database yet. Run: uv run python projects/rag/create_database.py"
        )
    print("Open http://127.0.0.1:8000 in your browser. Press Ctrl+C here to stop.")
    # 127.0.0.1 means only this computer can open the site.
    uvicorn.run(app, host="127.0.0.1", port=8000)
