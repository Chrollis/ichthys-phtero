# Ichthys Phtero

Single-user chat app: one conversation, one AI, one persona, one memory, N cells.

## Run locally

```bash
uv sync
cp .env.example .env    # fill in DEEPSEEK_API_KEY
uv run uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/docs

## Layout

- `app/main.py` - FastAPI app and routes
- `app/db/` - SQLite schema and connection helper
- `app/llm.py` - DeepSeek client
- `scripts/` - one-off utilities

Design notes live in `docs/` (not tracked by git).
