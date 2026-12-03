# LLM Observability Platform

A production-minded starter for monitoring LLM application executions. It captures traces, token usage, latency, estimated cost, errors, and optional quality scores, then exposes analytics through FastAPI and Streamlit.

## Features
- Trace ingestion and execution history
- Prompt/completion/total token accounting
- Configurable estimated token cost
- Latency, success/error status, model and application tracking
- Optional quality score (0–1)
- SQLite persistence and indexed queries
- FastAPI REST endpoints and Streamlit dashboard
- Python SDK helper to instrument an application function
- Automated tests with temporary databases

## Architecture

```text
LLM app / RAG / Agent -> Observability SDK -> FastAPI -> SQLite
                                                   |
                                             /metrics + /traces
                                                   |
                                             Streamlit dashboard
```

## Setup (Git Bash)

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Python 3.12 is recommended. Python 3.10–3.13 are the intended range.

## Run

Terminal 1:

```bash
uvicorn observability_api.main:app --reload
```

API docs: http://127.0.0.1:8000/docs
Health: http://127.0.0.1:8000/health

Terminal 2 — add demo records:

```bash
python scripts/seed_demo.py
```

Terminal 3 — dashboard:

```bash
streamlit run dashboard/app.py
```

Tests:

```bash
python -m pytest -q
```

## API example

```bash
curl -X POST "http://127.0.0.1:8000/traces" \
  -H "Content-Type: application/json" \
  -d '{"application":"support-rag","model":"demo-model","prompt_tokens":1200,"completion_tokens":300,"latency_ms":842.5,"status":"success","quality_score":0.91,"metadata":{"environment":"dev"}}'
```

Metrics: `GET /metrics`; history: `GET /traces?limit=50`.

## SDK example

```python
from observability_sdk import ObservabilityClient
client = ObservabilityClient("http://127.0.0.1:8000")

def call_llm(prompt):
    # Replace with your actual provider SDK call.
    return "Example response"

answer = client.track(
    call_llm, "Summarise this policy",
    application="policy-assistant", model="your-provider-model",
    prompt_tokens=120, completion_tokens=45, quality_score=0.88,
)
```

Use token counts returned by your provider rather than estimates. `track()` records errors and re-raises the original exception. Telemetry transport errors are intentionally swallowed so monitoring downtime does not change the application result; adjust this policy for fail-closed environments.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `OBSERVABILITY_DB_PATH` | `data/observability.db` | SQLite file |
| `OBSERVABILITY_API_URL` | `http://127.0.0.1:8000` | Dashboard URL |
| `INPUT_COST_PER_1M` | `0.15` | Illustrative USD input price per 1M tokens |
| `OUTPUT_COST_PER_1M` | `0.60` | Illustrative USD output price per 1M tokens |
| `MAX_TRACE_LIMIT` | `500` | Maximum history rows per request |
| `API_KEY` | empty | Optional shared API key |

The token prices are placeholders, not current provider prices. Set rates for the exact model and billing plan. Estimates omit provider-specific discounts, caching, regional rates and other billing adjustments.

## Production hardening
This is a portfolio-grade local starter, not a fully hardened hosted service. Before external deployment add robust identity/authentication, authorization, rate limiting, TLS, secret management, audit logging, PII redaction, retention policies, encryption, database migrations, PostgreSQL, observability for the observability service, and provider billing reconciliation. Avoid logging raw prompts/responses containing personal or confidential data. The optional shared API key is not a full identity system.

## Next milestones
1. Provider-specific adapters for real token usage.
2. Parent/child spans for multi-step RAG and agents.
3. Prompt versioning and evaluation datasets.
4. Alerts for latency, error-rate and cost thresholds.
5. OpenTelemetry-compatible distributed tracing.

## License
MIT. See [LICENSE](LICENSE).
