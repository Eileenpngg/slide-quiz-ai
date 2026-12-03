# SlideQuiz AI

AI-powered web app that converts lecture slides (PDF/PPTX) into key concepts and interactive quizzes — powered by Groq (Llama 3.3).

## Tech Stack

| Layer     | Technology                            |
|-----------|---------------------------------------|
| Backend   | Python, FastAPI, Uvicorn              |
| AI        | Groq API (llama-3.3-70b-versatile)   |
| Parsing   | PyMuPDF (PDF), python-pptx (PPTX)    |
| Frontend  | React 18, Vite                        |

## Project Structure

```
slide-quiz-ai/
├── Dockerfile                        # Container build for backend
├── requirements.txt                  # Production dependencies
├── requirements-dev.txt              # Dev + test dependencies
├── .env.example                      # Copy to .env and fill in your key
├── backend/
│   ├── main.py                       # App entry point — wires routers together
│   ├── store.py                      # Session storage (swap for Redis/DB)
│   ├── models/
│   │   └── schemas.py                # Pydantic request/response schemas
│   ├── routers/
│   │   ├── upload.py                 # POST /api/upload
│   │   ├── concepts.py               # POST /api/concepts
│   │   └── quiz.py                   # POST /api/quiz/generate, /api/quiz/check
│   └── services/
│       ├── parser.py                 # PDF and PPTX slide extraction
│       └── llm_client.py             # Groq API wrapper (swap to use other LLMs)
├── frontend/
│   ├── package.json
│   ├── vite.config.js                # Dev server + /api proxy to FastAPI
│   └── src/
│       ├── App.jsx                   # Top-level state machine
│       ├── index.css
│       ├── api/
│       │   └── client.js             # All fetch calls in one place
│       └── components/
│           ├── Header.jsx            # Logo + Student/Teacher mode toggle
│           ├── StepBar.jsx           # 4-step progress indicator
│           ├── UploadZone.jsx        # Drag & drop file upload
│           ├── ConceptsList.jsx      # Concept cards + quiz config
│           ├── QuizView.jsx          # Interactive quiz (student) / answer key (teacher)
│           └── ResultsView.jsx       # Score + per-question feedback
└── tests/
    ├── test_parser.py                # Unit tests for PDF/PPTX parsing
    └── test_api.py                   # Integration tests for API endpoints
```

## Quickstart

### Backend

```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                               # add your GROQ_API_KEY
uvicorn backend.main:app --reload
# API running at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# App running at http://localhost:5173
```

> The Vite dev server proxies `/api/*` to FastAPI automatically — no CORS issues.

### Tests

```bash
pytest tests/ -v
```

### Docker

```bash
docker build -t slide-quiz-ai .
docker run -e GROQ_API_KEY=your_key_here -p 8000:8000 slide-quiz-ai
```

## API Endpoints

| Method | Endpoint              | Description                                  |
|--------|-----------------------|----------------------------------------------|
| POST   | `/api/upload`         | Upload PDF/PPTX → returns `session_id`        |
| POST   | `/api/concepts`       | Extract key concepts using Groq               |
| POST   | `/api/quiz/generate`  | Generate MCQ + T/F questions using Groq       |
| POST   | `/api/quiz/check`     | Score student answers, return explanations    |
| GET    | `/api/session/{id}`   | Full session state (debug / state recovery)   |
| GET    | `/api/health`         | Health check + active model name             |

Interactive Swagger docs: **http://localhost:8000/docs**

## Configuration

Copy `.env.example` to `.env`:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile   # optional override
```

Get a free API key at [console.groq.com](https://console.groq.com).

## Analytics extension (in progress)

Quiz-attempt events stored in both PostgreSQL and ClickHouse, to compare a row store and a column store on the same analytical queries. All data is synthetic.

### How to run

Requires Docker with Compose v2 (tested with Docker 20.10.20, Compose v2.12.1, Apple Silicon).

```bash
cp .env.example .env        # skip if you already have a .env; then add the DB variables to it
docker compose up -d        # start PostgreSQL and ClickHouse in the background
docker compose ps           # both services should show "running"
```

Check each database responds:

```bash
docker compose exec postgres psql -U slidequiz -d analytics -c "SELECT version();"
docker compose exec clickhouse clickhouse-client --user slidequiz --password <your password> -q "SELECT version()"
```

| Service    | Image                                    | Host port(s)                 |
|------------|------------------------------------------|------------------------------|
| PostgreSQL | `postgres:18.6`                          | `5433` (container port 5432) |
| ClickHouse | `clickhouse/clickhouse-server:26.8.36.3` | `8123` HTTP, `9000` native   |

PostgreSQL uses host port 5433 so it doesn't clash with a locally installed PostgreSQL on 5432. All ports listen on `127.0.0.1` only.

Stop: `docker compose stop` (keeps data). Remove containers: `docker compose down` (keeps data volumes). Wipe everything including data: `docker compose down -v`.

## Future Extensions

- Swap `store.py` for Redis to support multi-user / persistent sessions
- Swap `llm_client.py` to support OpenAI or other LLM providers
- Stream LLM responses for faster perceived performance
- Export quiz as PDF or CSV for LMS import
- User accounts + spaced-repetition scheduling
- Deploy: FastAPI → Railway/Render, React → Vercel, with shared env vars
