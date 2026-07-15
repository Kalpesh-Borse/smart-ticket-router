"""Thin HTTP API in front of the router, so a separate frontend (Next.js) can use it.

This adds NO business logic. It only exposes the EXISTING route_ticket() over HTTP,
so the browser-based frontend can reach the Python backend. Categories, priority,
cleanup, extraction, validation, and prompts are all unchanged.

Run it with:
    uvicorn api_server:app --reload --port 8000
"""

import time

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ticket_router import extract_text_from_file, route_ticket
from ticket_router.samples import SAMPLE_TICKETS

app = FastAPI(title="Smart Ticket Router API", version="1.0.0")

# CORS = which web origins are allowed to call this API from a browser.
# The Next.js dev server runs on http://localhost:3000, so we allow it.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class RouteRequest(BaseModel):
    text: str


class RouteResponse(BaseModel):
    category: str
    priority: str
    assigned_team: str
    reasoning: str
    elapsed_ms: int


@app.get("/health")
def health() -> dict:
    """Simple check the frontend can use to confirm the API is up."""
    return {"status": "ok"}


@app.post("/route", response_model=RouteResponse)
def route(req: RouteRequest) -> RouteResponse:
    """Classify one ticket. Calls the unchanged route_ticket() and times it."""
    started = time.perf_counter()
    result = route_ticket(req.text)
    elapsed_ms = int((time.perf_counter() - started) * 1000)
    return RouteResponse(**result.to_output_dict(), elapsed_ms=elapsed_ms)


@app.post("/route/upload", response_model=RouteResponse)
async def route_upload(
    text: str = Form(""),
    file: UploadFile | None = File(None),
) -> RouteResponse:
    """Classify a ticket that may include an uploaded document (parsed to text first)."""
    combined = (text or "").strip()
    if file is not None:
        data = await file.read()
        doc_text = extract_text_from_file(file.filename or "", data)
        combined = (combined + "\n\n" + doc_text).strip()
    started = time.perf_counter()
    result = route_ticket(combined)
    elapsed_ms = int((time.perf_counter() - started) * 1000)
    return RouteResponse(**result.to_output_dict(), elapsed_ms=elapsed_ms)


@app.get("/samples")
def samples() -> list[dict]:
    """The sample tickets, for the 'try an example' feature in the UI."""
    return [{"id": t["id"], "text": t["text"]} for t in SAMPLE_TICKETS]


@app.post("/benchmark")
def benchmark(manual_seconds_per_ticket: int = 45) -> dict:
    """Route every sample ticket and compare AI time vs an estimated manual time."""
    rows = []
    ai_total_ms = 0
    for t in SAMPLE_TICKETS:
        started = time.perf_counter()
        result = route_ticket(t["text"])
        ms = int((time.perf_counter() - started) * 1000)
        ai_total_ms += ms
        rows.append({"id": t["id"], "text": t["text"], **result.to_output_dict(), "elapsed_ms": ms})
    count = len(SAMPLE_TICKETS)
    manual_total_ms = count * manual_seconds_per_ticket * 1000
    return {
        "rows": rows,
        "count": count,
        "ai_total_ms": ai_total_ms,
        "manual_total_ms": manual_total_ms,
        "speedup": round(manual_total_ms / ai_total_ms, 1) if ai_total_ms else None,
    }
