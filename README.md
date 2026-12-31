# Generative AI

My coursework and projects for learning generative AI with Python and LangChain.

## Mood Chatbot

A chatbot that answers in the mood you choose: angry, sad or funny. It remembers the conversation, even when you switch moods.

![Mood Chatbot answering questions in different moods](images/chatbot.png)

Built with Streamlit and LangChain. It uses a model on Groq, and switches to Gemini if Groq is unavailable. The code is in [chatmodels/chat.py](chatmodels/chat.py).

## Deep Learning PDF Chat (RAG)

Ask questions about a deep learning PDF and get answers with page numbers. Select a page number to read that page of the book beside the answer. If the PDF does not have the answer, it says so.

![An answer about gradient descent next to the book page it came from](images/rag.png)

1. [create_database.py](projects/rag/create_database.py) downloads [The Little Book of Deep Learning](https://fleuret.org/francois/lbdl.html) by François Fleuret, splits it into chunks, turns each chunk into a vector and saves them in a Chroma database.
2. [rag.py](projects/rag/rag.py) takes your question, finds the 5 closest chunks and gives them to the model to write the answer.
3. [server.py](projects/rag/server.py) connects that code to the website in [frontend/](projects/rag/frontend/), made with HTML, CSS and JavaScript.

[app.py](projects/rag/app.py) is a simpler version of the screen, made with Streamlit.

After the set up below, create the database once, then start the website:

```bash
uv run python projects/rag/create_database.py
uv run python projects/rag/server.py
```

Open http://127.0.0.1:8000 in your browser.

## Set up

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), plus free API keys from [Groq](https://console.groq.com/keys) and [Google AI Studio](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/akhileshwarchandravanshi063-source/Generative-AI.git
cd Generative-AI
uv sync
cp .env.example .env
```

Add your keys to `.env`, then start the chatbot:

```bash
uv run streamlit run chatmodels/chat.py
```

## Folders

| Folder | What goes in it |
| --- | --- |
| `chatmodels/` | The chatbot, and one example for each chat model provider |
| `embeddingmodels/` | Examples that compare sentences by meaning |
| `notes/` | Notes from lessons, one file per topic |
| `notebooks/` | Lesson code and experiments, numbered in order |
| `projects/` | Bigger builds, one folder each |
| `data/` | Datasets and documents used by the code |

## Everyday commands

Run these from this folder.

| Task | Command |
| --- | --- |
| Start the chatbot | `uv run streamlit run chatmodels/chat.py` |
| Start the PDF chat | `uv run python projects/rag/server.py` |
| Open the notebooks | `uv run jupyter lab` |
| Run a script | `uv run python path/to/script.py` |
| Install a library | `uv add library-name` |
| Rebuild the environment | `uv sync` |

In VS Code, open a notebook, click **Select Kernel**, and choose `.venv`.

## API keys

Put keys in `.env`, never directly in code. Load them like this:

```python
import os
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GROQ_API_KEY")
```
