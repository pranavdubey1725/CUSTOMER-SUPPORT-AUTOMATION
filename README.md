# Customer Support Automation Platform

An end-to-end AI-powered support system that classifies, scores, routes, drafts replies for, and tracks support tickets — before a human reads them.

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [What This System Does](#what-this-system-does)
3. [Architecture Overview](#architecture-overview)
4. [Folder Structure](#folder-structure)
5. [Technology Stack & Why Each Was Chosen](#technology-stack--why-each-was-chosen)
6. [Feature Breakdown](#feature-breakdown)
7. [API Reference](#api-reference)
8. [Database Design](#database-design)
9. [ML Pipeline Design](#ml-pipeline-design)
10. [Design Decisions & Trade-offs](#design-decisions--trade-offs)
11. [Challenges Encountered & Solutions](#challenges-encountered--solutions)
12. [How to Run Locally](#how-to-run-locally)
13. [Environment Variables](#environment-variables)
14. [What Was Learned](#what-was-learned)
15. [Future Enhancements](#future-enhancements)

---

## Problem Statement

Support teams at mid-to-large SaaS companies receive thousands of tickets per month. The core problems are:

- **Repetition**: Agents spend 40%+ of their time writing the same replies to the same categories of questions
- **Misrouting**: Tickets land in the wrong queue, wasting agent time and delaying resolution
- **Missed urgency**: An angry customer threatening to cancel or file a lawsuit sits in a general queue for hours
- **No institutional memory**: When a new agent joins, they start from zero with no access to how similar issues were resolved before

This system solves all four problems automatically, the moment a ticket arrives.

---

## What This System Does

When a support ticket comes in, the system:

1. **Classifies intent** — reads the message and labels it: `billing`, `bug`, `cancellation`, or `general`
2. **Scores urgency** — rates how upset the customer is on a 1–5 scale based on language and keywords
3. **Routes the ticket** — assigns it to the correct agent queue based on intent + urgency combination
4. **Drafts a reply** — uses an LLM (Llama 3.3 via Groq) to write a contextual, empathetic reply draft
5. **Presents it to an agent** — the agent sees the draft pre-filled in the dashboard and can approve, edit, or reject
6. **Logs every decision** — every agent action is stored for metrics and future retraining

All of this happens in under 3 seconds from ticket submission.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│               FRONTEND (Streamlit)                   │
│  Tab 1: Submit Ticket                                │
│  Tab 2: Review Tickets (Approve / Edit / Reject)     │
│  Tab 3: Supervisor Metrics                           │
└────────────────────┬────────────────────────────────┘
                     │ HTTP (REST)
┌────────────────────▼────────────────────────────────┐
│               BACKEND (FastAPI)                      │
│                                                      │
│  POST /api/tickets         ← new ticket arrives      │
│  GET  /api/tickets         ← fetch all tickets       │
│  GET  /api/tickets/{id}    ← fetch one ticket        │
│  POST /api/tickets/{id}/respond  ← agent action      │
│  GET  /api/analytics/overview   ← supervisor metrics │
└──────┬──────────────────────────────────────────────┘
       │
       ├── classifier.py      → intent detection
       ├── sentiment.py       → urgency scoring
       ├── router.py          → queue assignment
       └── draft.py           → LLM reply generation
                                    │
                              Groq API (Llama 3.3)
┌──────────────────────────────────────────────────────┐
│               DATABASE (SQLite)                      │
│  Table: tickets                                      │
│  - id, subject, body, status                         │
│  - intent, urgency, queue                            │
│  - draft_reply, final_reply, agent_action            │
│  - created_at                                        │
└──────────────────────────────────────────────────────┘
```

### Data Flow (one ticket, end to end)

```
Customer submits ticket
        ↓
FastAPI receives POST /api/tickets
        ↓
classifier.py → scans for intent keywords → labels: billing/bug/cancellation/general
        ↓
sentiment.py → scans for urgency keywords → scores 1.0–5.0
        ↓
router.py → looks up (intent, is_urgent) in routing table → assigns queue
        ↓
draft.py → builds prompt with intent + urgency context → calls Groq API → returns draft
        ↓
All fields written to SQLite database
        ↓
Response returned to dashboard
        ↓
Agent sees: ticket body + intent + urgency + queue + pre-filled draft reply
        ↓
Agent clicks Approve / Send Edited / Reject
        ↓
POST /api/tickets/{id}/respond → logs action + final reply → marks ticket resolved
        ↓
Analytics endpoint aggregates all actions for supervisor view
```

---

## Folder Structure

```
customer-support-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── tickets.py        # All ticket routes (create, list, get, respond)
│   │   │   └── analytics.py      # Supervisor metrics endpoint
│   │   ├── core/
│   │   │   └── database.py       # SQLite connection + schema init
│   │   ├── models/
│   │   │   └── ticket.py         # Pydantic models (request/response shapes)
│   │   ├── services/
│   │   │   ├── classifier.py     # Keyword-based intent classifier
│   │   │   ├── sentiment.py      # Urgency scorer
│   │   │   ├── router.py         # Queue routing logic
│   │   │   └── draft.py          # Groq LLM draft generation
│   │   └── main.py               # FastAPI app entry point
│   ├── .env                      # API keys (never committed)
│   ├── requirements.txt
│   └── tickets.db                # SQLite database file (auto-created)
├── frontend/
│   └── dashboard.py              # Streamlit agent + supervisor dashboard
├── ml/                           # Reserved for future ML model training
├── tests/                        # Reserved for test suite
├── .gitignore
└── README.md
```

---

## Technology Stack & Why Each Was Chosen

| Technology | Role | Why chosen |
|---|---|---|
| **FastAPI** | Backend web framework | Automatic /docs UI, fast, async-ready, Pydantic built-in |
| **SQLite** | Database | Zero setup, built into Python, identical API to PostgreSQL for our use case |
| **Pydantic** | Data validation | Automatically validates incoming request shapes, rejects malformed data |
| **Groq (Llama 3.3-70b)** | LLM for reply drafting | Free tier, extremely fast inference, no credit card required |
| **Streamlit** | Frontend dashboard | Pure Python, fast to build, professional-looking, no JavaScript needed |
| **python-dotenv** | Environment variable management | Keeps API keys out of code |

### Why NOT the alternatives

- **PostgreSQL over SQLite**: PostgreSQL was the original plan but required `asyncpg` which needs Microsoft C++ Build Tools (not installed on this machine). SQLite is functionally identical for this project. Migration to PostgreSQL in production is a 2-line change.
- **React over Streamlit**: React was the original plan but Streamlit is pure Python, builds 10x faster, and looks professional enough for a portfolio project. It can be replaced with React later without touching the backend at all.
- **OpenAI over Groq**: OpenAI costs money per API call. Groq's free tier provides Llama 3.3-70b at no cost with sub-second response times thanks to their custom LPU hardware.

---

## Feature Breakdown

### 1. Intent Classification (`services/classifier.py`)

**How it works**: Keyword matching against four dictionaries — one per intent category. The system counts how many keywords from each category appear in the ticket text. The category with the highest count wins. If no keywords match, defaults to `general`.

**Intent categories**:
- `billing` — charge, refund, invoice, payment, billed, subscription, fee
- `bug` — error, crash, broken, not working, glitch, failing, freeze
- `cancellation` — cancel, unsubscribe, terminate, close my account
- `general` — catch-all for everything else

**Design note**: This is a keyword-based approach, not a trained ML model. The architecture is designed so that `classifier.py` can be swapped for a fine-tuned DistilBERT model without changing any other file. The interface is identical — input text, output intent string.

---

### 2. Urgency Scoring (`services/sentiment.py`)

**How it works**: Scans ticket text for urgency keywords organized by severity level 1–5. Checks from highest severity downward and returns the score of the first match. Defaults to 2.0 if no keywords match.

**Urgency scale**:
- `5` — lawsuit, legal action, scam, fraud, furious
- `4` — cancel, refund, angry, terrible, immediately, ridiculous
- `3` — frustrated, disappointed, still not fixed, multiple times
- `2` — confused, having trouble, doesn't work
- `1` — wondering, question, curious, thank you

**Escalation threshold**: Urgency >= 4.0 routes to an "urgent" queue variant.

---

### 3. Smart Routing (`services/router.py`)

**How it works**: A lookup table mapping `(intent, is_urgent)` tuples to queue names.

```
(billing,      urgent=True)  → billing-urgent
(billing,      urgent=False) → billing-general
(bug,          urgent=True)  → engineering-urgent
(bug,          urgent=False) → engineering-general
(cancellation, urgent=True)  → retention-urgent
(cancellation, urgent=False) → retention-general
(general,      urgent=True)  → support-urgent
(general,      urgent=False) → support-general
```

**Design note**: A lookup table was chosen over if/else chains because it is instantly readable, easily extensible (add a new intent = add one line), and trivially testable.

---

### 4. AI Reply Drafting (`services/draft.py`)

**How it works**: Builds a structured prompt containing the ticket subject, body, detected intent, and a tone instruction derived from the urgency score. Sends to Groq's `llama-3.3-70b-versatile` model and returns the text response.

**Tone mapping**:
- Urgency >= 4 → "The customer is very upset. Be extra empathetic and apologetic."
- Urgency >= 3 → "The customer is frustrated. Be warm and reassuring."
- Urgency < 3  → "The customer is calm. Be friendly and helpful."

**Model parameters**:
- `temperature: 0.5` — balanced between consistency and natural variation
- `max_tokens: 200` — keeps drafts concise, under ~100 words

**Model note**: Originally configured for `llama3-8b-8192` which was decommissioned by Groq mid-project. Migrated to `llama-3.3-70b-versatile` which is more capable.

---

### 5. Database (`core/database.py`)

**Schema**:

```sql
CREATE TABLE tickets (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    subject      TEXT NOT NULL,
    body         TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT 'open',
    intent       TEXT,
    urgency      REAL,
    queue        TEXT,
    draft_reply  TEXT,
    final_reply  TEXT,
    agent_action TEXT,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

`agent_action` stores what the agent did: `approved`, `edited`, or `rejected`. This is the feedback signal for future model retraining — approved means the AI was right, edited means here is what it should have said.

**Connection pattern**: Each request opens a fresh `sqlite3` connection and closes it after use. Appropriate for SQLite. For PostgreSQL in production, a connection pool would replace this.

**Schema evolution across development**:
- v1: id, subject, body, status
- v2: + intent, urgency, queue
- v3: + draft_reply, final_reply, agent_action

---

### 6. Agent Dashboard (`frontend/dashboard.py`)

**Submit Ticket tab**: Form with subject and body fields. On submit, calls POST /api/tickets, displays intent/urgency/queue as metrics cards, and shows the AI draft reply.

**Review Tickets tab**: Lists all tickets filterable by status. Each ticket expands to show the full message, AI draft in an editable text area, and three action buttons (Approve / Send Edited / Reject). Resolved tickets show what action was taken and the final reply sent.

**Supervisor Metrics tab**: Calls GET /api/analytics/overview. Displays total/open/resolved counts, AI deflection rate, agent action breakdown, intent distribution, queue distribution, and urgency distribution as progress bars.

---

### 7. Analytics (`api/analytics.py`)

**Deflection rate**: Percentage of resolved tickets where the agent approved the AI draft without editing.
Formula: `approved / resolved * 100`. A high deflection rate means the AI is writing good drafts. Industry target: >= 60%.

---

## API Reference

### `POST /api/tickets`
Submit a new ticket. Triggers the full pipeline.

**Request:**
```json
{ "subject": "string", "body": "string" }
```

**Response:**
```json
{
  "id": 1,
  "subject": "string",
  "body": "string",
  "status": "open",
  "intent": "billing",
  "urgency": 4.0,
  "queue": "billing-urgent",
  "draft_reply": "string"
}
```

### `GET /api/tickets`
Returns all tickets ordered by newest first.

### `GET /api/tickets/{ticket_id}`
Returns a single ticket by ID. Returns 404 if not found.

### `POST /api/tickets/{ticket_id}/respond`
Log an agent action. Marks ticket as resolved.

**Request:**
```json
{ "action": "approved | edited | rejected", "final_reply": "string" }
```

### `GET /api/analytics/overview`
Returns aggregated supervisor metrics.

---

## Database Design

SQLite was chosen over PostgreSQL because it requires zero setup, is built into Python's standard library, and uses a single file that is easy to inspect and recreate during development. All SQL queries used are standard and will run on PostgreSQL without modification.

**Migration path to PostgreSQL**: Replace `sqlite3.connect(DB_PATH)` in `database.py` with a `psycopg2` or `asyncpg` connection string. No SQL changes required.

The schema evolved three times during development. Each change required deleting and recreating the database file since no migration tool (Alembic) was configured. In production with real data, `alembic upgrade head` would handle schema changes safely.

---

## ML Pipeline Design

### Current approach: Keyword matching

Both the intent classifier and sentiment scorer use keyword dictionaries. This was a deliberate MVP choice:
- Zero dependencies
- Instant inference (microseconds)
- Fully inspectable and debuggable
- Accurate enough for demo purposes

### Upgrade path: Fine-tuned DistilBERT with LoRA

The original project spec describes upgrading to a fine-tuned DistilBERT model using LoRA (Low-Rank Adaptation), which trains only ~0.88% of the model's 66M parameters. The service interface in `classifier.py` is designed so this upgrade requires changing only that one file.

### Upgrade path: RAG-based drafting

The current draft service sends only the ticket + metadata to the LLM. The full spec describes Retrieval-Augmented Generation: embedding all resolved tickets using `sentence-transformers/all-MiniLM-L6-v2`, storing 384-dimensional vectors in pgvector, and retrieving the 3 most similar resolved tickets as context. This would ground the LLM in real past resolutions rather than generating from scratch, significantly reducing hallucination.

---

## Design Decisions & Trade-offs

### Synchronous over async database calls
FastAPI supports async database access. Synchronous `sqlite3` was used because SQLite doesn't support true async I/O, the project runs as a single-user development tool, and adding async complexity without benefit would obscure the learning value.

### Keyword classifier over ML model
A trained model would be more accurate on ambiguous tickets. Keyword matching was chosen because it works immediately, is fully transparent, is accurate enough for the demo, and the interface is identical so upgrading is a one-file change.

### Streamlit over React
React would produce a more polished UI with real-time updates. Streamlit was chosen because it is pure Python, builds in ~100 lines, and looks professional enough for a portfolio project without requiring JavaScript knowledge.

### Groq over OpenAI
Groq's free tier provides Llama 3.3-70b at no cost with sub-second response times. OpenAI costs money per call. The code is structured so switching to OpenAI requires changing 3 lines in `draft.py`.

### Per-request DB connections over connection pooling
Each API call opens and closes its own SQLite connection. In production with PostgreSQL and concurrent users, a connection pool (SQLAlchemy, asyncpg) would be required. For single-user development with SQLite, per-request connections are simpler and adequate.

---

## Challenges Encountered & Solutions

### Python 3.9 + Windows build tools
`asyncpg` and newer `greenlet` versions require Microsoft C++ Build Tools to compile on Windows with Python 3.9. Solution: dropped `asyncpg`, switched to `sqlite3` (built into Python), switched to `psycopg2-binary` (pre-compiled wheels) for any future PostgreSQL use.

### Groq model decommissioned mid-project
`llama3-8b-8192` was decommissioned by Groq during development. Fix: one-line change in `draft.py` to `llama-3.3-70b-versatile`. The new model is more capable.

### uvicorn `--reload` crashing on Python 3.9/Windows
The `--reload` flag caused uvicorn to immediately crash due to a multiprocessing/signal handling incompatibility on Python 3.9 with Windows. Solution: run without `--reload` and restart manually when code changes.

### Database schema changes during development
Each new column added to the tickets table broke the existing database file. Without Alembic configured, the solution was to delete and recreate `tickets.db`. This is acceptable during early development with no real data.

### `.env` file location mismatch
The Groq API key in `.env` was placed in the project root, but uvicorn runs from `backend/`. `load_dotenv()` looks relative to the working directory. Solution: maintain a `.env` file inside `backend/`.

### Port 8000 already in use
Multiple uvicorn processes accumulated from the `--reload` crash loop. Solution: `netstat -ano | findstr :8000` to identify PIDs, `taskkill /PID <id> /F` to kill them.

### pip upgrade breaking venv
Attempting `pip install --upgrade pip` on Python 3.9/Windows caused a mid-upgrade permissions error that corrupted the pip executable. Solution: delete and recreate the venv, use `python -m pip` instead of `pip` directly.

---

## How to Run Locally

### Prerequisites
- Python 3.9+
- A Groq API key (free at console.groq.com)

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
python -m pip install fastapi uvicorn pydantic python-multipart python-dotenv groq streamlit requests
uvicorn app.main:app
```

Backend runs at http://localhost:8000
Interactive API docs at http://localhost:8000/docs

### Frontend

Open a second terminal:

```bash
cd frontend
streamlit run dashboard.py
```

Dashboard runs at http://localhost:8501

---

## Environment Variables

Create `backend/.env` with:

```
GROQ_API_KEY=your_key_here
```

Get a free key at https://console.groq.com

---

## What Was Learned

### Backend Engineering
- How to structure a FastAPI project with separation of concerns (api/, services/, models/, core/)
- How Pydantic validates incoming request data automatically and rejects malformed payloads
- How to use SQLite for development with a clean migration path to PostgreSQL
- Why virtual environments are essential and how they isolate project dependencies
- The difference between synchronous and asynchronous database access and when each is appropriate

### AI / ML Engineering
- How keyword-based classifiers work and when they are appropriate vs when a neural model is needed
- How to design clean interfaces so a keyword classifier can be swapped for a neural model without breaking anything else
- How to write effective LLM prompts for a specific task (support reply drafting)
- How temperature controls LLM output consistency vs creativity
- What RAG (Retrieval-Augmented Generation) is and why it reduces hallucination
- What LoRA is and why it enables per-tenant model fine-tuning at scale

### System Design
- How to design a pipeline where each step is independently replaceable
- Why routing logic belongs in a lookup table rather than nested if/else
- How feedback loops (approve/edit/reject) turn a static AI tool into a system that can improve continuously
- How deflection rate translates AI accuracy into a business metric that stakeholders understand

### Professional Practices
- Why `.env` files must never be committed to Git and how `.gitignore` protects them
- How `requirements.txt` communicates exact dependencies to other developers
- How database schema changes require migration tooling (Alembic) in production
- How to use Git commits to checkpoint working states during development

---

## Future Enhancements

1. **RAG pipeline** — embed all resolved tickets, store in pgvector, retrieve top-3 similar when drafting replies
2. **Fine-tuned intent model** — replace keyword classifier with DistilBERT + LoRA fine-tuned on real ticket data
3. **Real-time escalation** — WebSocket push to senior agents when urgency >= 4 ticket arrives
4. **Per-tenant LoRA adapters** — each business gets a custom fine-tuned model trained on their ticket history
5. **Email webhook** — Postmark inbound webhook so tickets arrive directly from email
6. **Alembic migrations** — replace manual DB deletion with proper schema migration tool
7. **PostgreSQL + pgvector** — production-grade database with vector search support
8. **Docker Compose** — one-command startup for all services
9. **GitHub Actions CI** — automated testing on every push
10. **Test suite** — unit tests for classifier, sentiment scorer, and router; integration tests for all API endpoints
