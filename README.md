# AI Playground

Small Python experiments for web scraping and AI-generated responses.

- `website-summarizer/` fetches a webpage and summarizes its content with Gemini.
- `chatbot/` contains a Jupyter Notebook chatbot experiment.
- `RAG/` contains a Gradio question-answering demo grounded in local company knowledge files.

## RAG Demo

The RAG prototype is implemented in [RAG/demo.ipynb](RAG/demo.ipynb). It loads selected
Markdown files into an in-memory knowledge dictionary, finds documents whose keys appear
in a question, and supplies those documents as context to a Groq-hosted chat model.
This is a lightweight, file-backed retrieval experiment; it does not use a vector
database or embeddings.

### Knowledge Base

The notebook expects these project-relative paths:

```text
RAG/
  demo.ipynb
  knowledge-base/
    employees/   # employee profiles
    products/    # product descriptions
    contracts/   # present in the repository, not loaded by this notebook
    company/     # present in the repository, not loaded by this notebook
```

At startup, the notebook reads files directly from `knowledge-base/employees/*` and
`knowledge-base/products/*` into memory. Employee lookup keys come from the final
space-delimited part of each filename; product keys use the full filename without its
extension. Add or edit Markdown files in those two loaded folders to change the demo's
retrievable content, then rerun the notebook's loading cells.

### Retrieval and Chat Flow

For each question, `get_relevant_context` removes punctuation, lowercases the remaining
text, and splits it into words. Any word matching a knowledge-dictionary key adds the
associated file contents to the prompt; if nothing matches, the prompt says that no
additional context was found. The system prompt combines this context with instructions
to answer briefly and admit uncertainty. Gradio conversation history is then added
before the new user question and sent to the configured chat model.

The notebook sanitizes each history entry to only its `role` and string `content`, and
passes only `user` and `assistant` entries. This avoids forwarding extra Gradio fields
such as `metadata` to the OpenAI-compatible API.

### Setup and Run

Install the project dependencies from the repository root and provide a Groq API key in
the root `.env` file:

```powershell
py -3.13 -m venv .venv-rag313
.\.venv-rag313\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On Windows, use Python 3.13 for the pinned RAG dependencies. The pinned NumPy and SciPy
versions do not provide Python 3.15 wheels, so pip tries to build NumPy from source and
requires a C compiler.

```dotenv
GROQ_API_KEY=your_groq_api_key
```

Then start Jupyter with `RAG` as the working directory so the notebook's relative
`knowledge-base/...` paths resolve correctly:

```powershell
Set-Location RAG
jupyter notebook demo.ipynb
```

Run the notebook cells from top to bottom. The model name and Groq-compatible API
endpoint are set in the setup cell (`MODEL` and `GROQ_BASE_URL`).

### Scope and Troubleshooting

- Retrieval is exact keyword-to-key matching after punctuation removal, not semantic
  search. Ask questions using an employee key or product name represented in the
  knowledge dictionary.
- The current notebook loads employee and product files only. Files under `company/`
  and `contracts/` are not included in answers unless the loading logic is extended.
- The employee key is only the last name token in each filename. People sharing that
  token can overwrite one another in the dictionary; use distinct filename keys or
  adjust the loader if this affects your data.
- If the key is missing, verify `GROQ_API_KEY` in the root `.env` file and rerun the
  setup cell. If knowledge is empty or unrelated, confirm Jupyter was started from
  `RAG` and rerun the file-loading cells after changing the Markdown files.
- If the API rejects a request, rerun the chat function cell and confirm history is
  reduced to `role` and string `content` fields before messages are sent.

## Website Summarizer

The script fetches a webpage, extracts up to 2,000 characters of page text, and asks Gemini for a structured Markdown summary.

## Setup

Python 3.10 or newer is recommended.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the repository root:

```dotenv
GOOGLE_API_KEY=your_gemini_api_key
WEBSITE_URL=https://www.udemy.com
GEMINI_MODEL=gemini-4-hydrogen
```

Keep API keys out of source control. `.env` is already excluded by `.gitignore`.

## Run

Run the summarizer with the configured website:

```powershell
Set-Location website-summarizer
python main.py
```

Override the configured website or model for one run:

```powershell
python main.py https://example.com --model gemini-4-hydrogen
```

## Chatbot Notebook

Start Jupyter from the repository root:

```powershell
jupyter notebook
```

Open `chatbot/main.ipynb` and select the project virtual environment as the notebook kernel.

## Troubleshooting

- Ensure the virtual environment is active and required packages are installed.
- Verify `GOOGLE_API_KEY` is set in `.env`.
