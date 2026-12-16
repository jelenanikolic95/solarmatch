# SolarMatch

FastAPI project.

## Getting started

```bash
uv sync
cp .env.example .env
uv run uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000/api/v1/health
- Docs: http://127.0.0.1:8000/docs

## Tests

```bash
uv run pytest
```

## Structure

```
app/
  main.py          # creates the FastAPI app
  core/config.py   # settings (.env)
  api/router.py    # main router
  api/routes/      # endpoints
  schemas/         # Pydantic schemas (request/response)
  models/          # database models
  services/        # business logic
tests/
```
