# Deep Research Agent

**Live Demo:** (https://deep-research-agent-wr8v.onrender.com)

A multi-agent research application that plans search queries, runs concurrent web lookups with timeout protection, synthesizes a long-form Markdown report, and pushes a formatted summary to mobile.

## Architecture

The pipeline is coordinated by `research_manager.py`, which streams execution state to the UI via Python async generators (`yield`) and passes typed data between four specialized agents:

1. **Planner (`planner_agent.py`)** — Decomposes a user prompt into targeted search queries using Pydantic schemas (`output_type`) for deterministic handoffs.
2. **Search (`search_agent.py`)** — Runs parallel web searches (`ddgs`) using `asyncio`, with per-query timeout guards (`asyncio.wait_for`), explicit engine routing, and graceful fallback when upstream engines rate-limit or time out.
3. **Writer (`writer_agent.py`)** — Synthesizes gathered context into a structured `ReportData` object containing an executive summary, full Markdown report, and follow-up questions.
4. **Notifier (`email_agent.py` + `messenger.py`)** — Formats a concise research brief and dispatches a push notification via the Pushover API.

## Key Engineering Choices

* **Contract-driven agent handoffs:** Enforced Pydantic models between the Planner, Writer, and orchestrator instead of parsing raw LLM strings.
* **Non-blocking concurrency:** Search tasks execute concurrently with `asyncio` so slow or unresponsive search backends cannot stall the entire pipeline.
* **Provider-agnostic model routing:** Runs `gemini-3.1-flash-lite` through the OpenAI Agents SDK via Google's OpenAI-compatible endpoint, making model swaps a one-line config change.
* **Live progress streaming:** Streams intermediate pipeline states (`Planning`, `Searching`, `Writing`, `Notifying`) directly to the Gradio frontend (`app.py`).

## Stack

* **Backend & Orchestration:** Python, `asyncio`, OpenAI Agents SDK, Pydantic
* **Model & Tools:** Google Gemini (`gemini-3.1-flash-lite`), `ddgs`, Pushover API
* **Frontend & Hosting:** Gradio, Render

## Local Setup

```bash
git clone [https://github.com/vivek-codes123/deep-research-agent.git](https://github.com/vivek-codes123/deep-research-agent.git)
cd deep-research-agent
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
PUSHOVER_USER=your_pushover_user_key
PUSHOVER_TOKEN=your_pushover_app_token
```

Run the application:

```bash
python app.py
```
