"""Streamlit web form for the Smart Ticket Router.

Run it with:  streamlit run app.py

A non-technical user can paste a ticket, click a button, and read the result —
both as a friendly card and as the raw JSON the system actually returns.
"""

import json
import time

import streamlit as st

from ticket_router import config, extract_text_from_file, has_real_content, route_ticket
from ticket_router.samples import SAMPLE_TICKETS

st.set_page_config(page_title="Smart Ticket Router (Memsy)", page_icon="🎫", layout="centered")

_PRIORITY_COLOR = {"High": "#e5484d", "Medium": "#f5a623", "Low": "#30a46c"}


def _show_json(data: dict) -> None:
    with st.expander("Raw JSON (what the system returns)"):
        st.code(json.dumps(data, indent=2, ensure_ascii=False), language="json")


def _render_result(result, elapsed: float) -> None:
    """Show the decision as a readable card plus the raw JSON."""
    data = result.to_output_dict()

    # Not a usable ticket -> bounce back to the user with the clarification message.
    if data["category"] == "Insufficient / Irrelevant":
        st.warning("⚠️ " + data["reasoning"])
        _show_json(data)
        return

    if data["category"] == "Other / Needs Review":
        st.info("A genuine Memsy issue that doesn't fit a standard category — routed to a human to review.")

    color = _PRIORITY_COLOR.get(data["priority"], "#888")
    st.markdown(f"### {data['category']}")
    st.markdown(
        f"**Priority:** <span style='color:{color};font-weight:700'>{data['priority']}</span> &nbsp;|&nbsp; "
        f"**Team:** {data['assigned_team']}",
        unsafe_allow_html=True,
    )
    st.info(data["reasoning"])
    st.caption(f"Routed in {elapsed:.2f} seconds")
    _show_json(data)


st.title("🎫 Smart Ticket Router")
st.caption("Reads a Memsy support ticket and routes it — category, priority, team, and why — as structured JSON.")

if not config.OPENAI_API_KEY:
    st.warning(
        "No `OPENAI_API_KEY` found. Copy `.env.example` to `.env` and add your key. "
        "Without it, the app still runs but every ticket falls back to *Needs Review* "
        "(this is the graceful-failure behaviour, not a crash)."
    )

# Sidebar: load a sample ticket to try.
st.sidebar.header("Try a sample ticket")
sample_labels = ["— none —"] + [f"{t['id']}: {t['text'][:40]}..." for t in SAMPLE_TICKETS]
choice = st.sidebar.selectbox("Load an example", sample_labels)
prefill = ""
if choice != "— none —":
    idx = sample_labels.index(choice) - 1
    prefill = SAMPLE_TICKETS[idx]["text"]

ticket_text = st.text_area("Paste a support ticket", value=prefill, height=160, placeholder="e.g. Ingestion is returning 502s and our app is down…")
uploaded_file = st.file_uploader(
    "…or attach a document (optional)", type=["txt", "log", "md", "csv", "pdf"]
)

if st.button("Route ticket", type="primary"):
    combined = ticket_text.strip()
    if uploaded_file is not None:
        try:
            doc_text = extract_text_from_file(uploaded_file.name, uploaded_file.getvalue())
            combined = (combined + "\n\n" + doc_text).strip()
        except Exception as exc:  # noqa: BLE001
            st.error(f"Couldn't read the attached file: {exc}")

    if not has_real_content(combined):
        st.warning(
            "⚠️ Please enter a support message or attach a document describing a real Memsy issue."
        )
    else:
        with st.spinner("Routing…"):
            started = time.perf_counter()
            result = route_ticket(combined)
            elapsed = time.perf_counter() - started
        _render_result(result, elapsed)

# --- Batch demo + before/after comparison (deliverable #4 & #5) ---
st.divider()
with st.expander("Run all 20 sample tickets (batch demo + before/after time)"):
    manual_seconds = st.number_input(
        "Estimated manual routing time per ticket (seconds)", min_value=5, max_value=600, value=45, step=5,
        help="A rough estimate of how long a human takes to read a ticket and decide category/priority/team.",
    )
    if st.button("Run batch demo"):
        rows = []
        total_ai = 0.0
        progress = st.progress(0.0)
        for i, t in enumerate(SAMPLE_TICKETS, start=1):
            started = time.perf_counter()
            result = route_ticket(t["text"])
            elapsed = time.perf_counter() - started
            total_ai += elapsed
            rows.append({
                "id": t["id"],
                "ticket": t["text"][:50] + ("…" if len(t["text"]) > 50 else ""),
                "category": result.category.value,
                "priority": result.priority.value,
                "team": result.assigned_team.value,
                "seconds": round(elapsed, 2),
            })
            progress.progress(i / len(SAMPLE_TICKETS))
        st.dataframe(rows, use_container_width=True)

        n = len(SAMPLE_TICKETS)
        manual_total = n * manual_seconds
        col1, col2, col3 = st.columns(3)
        col1.metric("Manual (estimate)", f"{manual_total/60:.1f} min")
        col2.metric("AI total", f"{total_ai:.1f} s")
        if total_ai > 0:
            col3.metric("Speed-up", f"~{manual_total/total_ai:.0f}×")
