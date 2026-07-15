# Smart Ticket Router — Frontend (Next.js)

A professional web UI for the Smart Ticket Router. It talks to the Python backend
over HTTP; it does **not** contain any routing logic itself.

## Prerequisites

- Node.js 18+ and npm
- The Python backend running (see below)

## Run it (two terminals)

**Terminal 1 — the backend API** (from the project root):
```bash
source .venv/bin/activate
uvicorn api_server:app --reload --port 8000
```

**Terminal 2 — the frontend** (from this `frontend/` folder):
```bash
cp .env.local.example .env.local     # points at http://localhost:8000
npm install
npm run dev
```
Then open http://localhost:3000

## Structure

```
frontend/
  app/
    layout.tsx     # page shell + header (applies to every page)
    page.tsx       # the main dashboard page
    globals.css    # Tailwind styles
  components/
    TicketRouter.tsx  # the form + state (client component)
    ResultCard.tsx    # renders the routing result / clarification panel
  lib/
    api.ts         # the single function that calls the backend
    types.ts       # the result shape
```
