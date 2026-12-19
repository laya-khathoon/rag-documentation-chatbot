# PageSage

PageSage is an AI-powered chatbot that answers user questions based on information retrieved from uploaded documents using Retrieval-Augmented Generation (RAG). Ask your PDFs, and get answers with their source pages.

[![Live demo](https://img.shields.io/badge/live%20demo-PageSage-brightgreen)](https://rag-documentation-chatbot.vercel.app)

## Screenshots

### Home screen

![PageSage home screen](docs/screenshots/2-pagesage-home.png)

### Answer with sources

![PageSage answering a question with page sources](docs/screenshots/3-pagesage-answer.png)

## Features

- Retrieve relevant information from PDF documents.
- Answer questions using document content.
- FastAPI backend for API operations.
- React frontend for user interaction.
- Vector storage for document retrieval.

## Technologies Used

- **Language:** Python, JavaScript
- **Backend:** FastAPI
- **Frontend:** React, Vite
- **Libraries:** LangChain, ChromaDB, PyMuPDF, and Google's Gemini embedding model through `langchain-google-genai` (no local embedding model to download)

## Project Structure

```text
rag-documentation-chatbot/
├── backend/
│   └── app/
│       ├── main.py            # the whole FastAPI app lives in this one file
│       └── requirements.txt
├── frontend/                  # React + Vite app
│   └── src/
│       ├── App.jsx            # the main chat screen
│       ├── App.css
│       └── main.jsx
├── documents/                 # bundled sample.pdf for first-time demos
├── docs/                      # screenshots used in this README and ARCHITECTURE.md
├── render.yaml                # Render deployment blueprint
├── START-HERE.txt
├── README.md
└── .gitignore
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for how the frontend, backend, sessions and vector store fit together.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/laya-khathoon/rag-documentation-chatbot.git
cd rag-documentation-chatbot
```

### 2. Start the Backend

Get a free Gemini API key from Google AI Studio
(https://aistudio.google.com) and set it as an environment variable:

```bash
export GOOGLE_API_KEY="your-key-here"
```

Then install the dependencies and start the server:

```bash
cd backend
pip install -r app/requirements.txt
uvicorn app.main:app --reload
```

Backend URL: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 3. Start the Frontend

Open a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed in the terminal.

The frontend reads the backend address from `VITE_API_URL` and falls back to
`http://127.0.0.1:8000` when it is unset, so a local run needs no extra setup.
For a deployed frontend, set it in the host's environment settings (on Vercel:
Project Settings > Environment Variables) to the backend's public address.

## Configuration

Everything is set through environment variables. The backend reads three of
them; the frontend reads one.

| Variable | Where | Default | What it does |
| --- | --- | --- | --- |
| `GOOGLE_API_KEY` | backend | none, required | Gemini key used for embeddings and answers. Get one free at https://aistudio.google.com. |
| `ALLOWED_ORIGINS` | backend | empty | Comma-separated list of frontend origins allowed by CORS, for example `https://rag-documentation-chatbot.vercel.app`. A deployed frontend needs its own URL here or the browser blocks every request. |
| `RELEVANCE_LIMIT` | backend | `0.6` | Lowest similarity score a chunk needs before it is treated as relevant to the question. |
| `VITE_API_URL` | frontend | `http://127.0.0.1:8000` | Backend address the browser calls. |

Never commit a key. On Render, set `GOOGLE_API_KEY` in the dashboard; on Vercel,
set `VITE_API_URL` in the project settings. `render.yaml` asks for the Python
3.11.9 runtime and keeps the key out of the repository.

## How It Works

1. An uploaded PDF is split into small text chunks.
2. Each chunk is turned into an embedding (a list of numbers that
   captures its meaning) with Google's embedding model and stored in a
   Chroma vector database.
3. A question is embedded the same way, and the database returns the
   most similar chunks.
4. The Gemini language model writes the answer using only those chunks,
   and the app lists the source pages. Because several chunks usually come
   from the same page, the list is trimmed to one entry per page (first
   match wins) so a citation list of five means five different pages.
5. Each answer has a copy button, so the text can be pasted into notes or an
   application without selecting it by hand.

## Tests

The backend has an offline test suite for the source list that appears under an
answer (one entry per page, first-seen order kept, long file names shortened):

```bash
cd backend
python -m pytest tests -q
```

43 tests, no API key, no network.

## Deployment

PageSage is live at https://rag-documentation-chatbot.vercel.app

- Frontend: Vercel, with
  the backend address set in the VITE_API_URL environment variable.
- Backend: Render free web service (see render.yaml). The
  GOOGLE_API_KEY environment variable must be set in the Render
  dashboard. Free services sleep after 15 minutes without traffic and
  take about a minute to wake up.
- Privacy: each visitor's uploads are stored in their own session
  collection, and the bundled documents/sample.pdf powers first-time
  demos. On the Gemini free tier, Google may use content to improve its
  products - do not upload private documents.

## Troubleshooting

- **"The free daily limit for answers is reached."** The Gemini free tier ran out
  for the day. It resets at midnight Pacific time; the app does not retry a
  per-day quota error because retrying cannot succeed.
- **A question fails once and works on the next try.** Free-tier models return
  short-lived 503 and per-minute 429 errors. The app retries three times, waiting
  5 and then 10 seconds, before it gives up.
- **An upload is slow.** The free embedding quota is 100 requests per minute. The
  embedding call keeps a rolling count of the last minute and waits instead of
  failing, so a large PDF can pause for a few seconds.
- **The browser console shows a CORS error.** The frontend's origin is missing
  from `ALLOWED_ORIGINS` on the backend.
- **The first question after a quiet spell takes a while.** The backend runs on a
  free Render plan, which stops the service when there is no traffic.

## Future Improvements

- Restore reranking of retrieved chunks.
- Support multiple PDF documents per session with delete/clear.
- Show upload history per session.

## More documentation

- `docs/ARCHITECTURE.md` - how the backend, the vector store and the frontend fit together.
- `START-HERE.txt` - the shortest path from a clean clone to a running app, including the free deploy steps.

## Author

Laya Khathoon V
