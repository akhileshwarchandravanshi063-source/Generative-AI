# Generative AI

My coursework and projects for learning generative AI.

## Folders

| Folder | What goes in it |
| --- | --- |
| `notes/` | Notes from lessons, one file per topic |
| `notebooks/` | Lesson code and experiments, numbered in order |
| `projects/` | Bigger builds, one folder each |
| `data/` | Datasets and documents used by the code |

## Everyday commands

Run these from this folder.

| Task | Command |
| --- | --- |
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
key = os.getenv("PROVIDER_API_KEY")
```
