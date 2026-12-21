# SolarMatch

FastAPI backend for SolarMatch, a marketplace where homeowners get and compare solar installation quotes.
The frontend (Vue 3) is in [`frontend/`](frontend/README.md).

## Setup

The app won't start if one is missing from .env.

## Run everything in Docker

Database, backend and frontend with one command:

```bash
docker compose up --build
```

- App: http://localhost:3000
- API docs: http://localhost:3000/docs
- On start the backend runs the migrations and adds the demo users and houses.
- Stop with `docker compose down`. The data stays; `docker compose down -v` also deletes it.

## Run for development

Backend, with hot reload on http://127.0.0.1:8000:

```bash
uv sync
docker compose up -d --wait db redis   # PostgreSQL on 5432, Redis on 6380
uv run alembic upgrade head            # create the tables
uv run python -m app.seed              # demo users and houses (safe to re-run)
uv run uvicorn app.main:app --reload
```

Frontend, on http://localhost:5173 (it forwards `/api` to the backend above):

```bash
cd frontend
npm install
npm run dev
```

## Demo logins

Every demo account uses the password `Solar2026!`.

| Email | Role | Has |
|---|---|---|
| `hannah@example.com` | homeowner | 2 houses (CA, AZ); 482 Juniper Lane has 2 quotes |
| `marcus@example.com` | homeowner | 2 houses (TX, CA); 903 Live Oak St has 1 quote |
| `sales@sunrisesolar.example` | installer | Sunrise Solar Co. |
| `hello@brightpeak.example` | installer | Bright Peak Energy |

Demo quotes: Sunrise Solar and Bright Peak on 482 Juniper Lane, Sunrise Solar on 903 Live Oak St.

## API

| Method | Path | Who | What it does |
|---|---|---|---|
| POST | `/api/houses` | homeowner | add a house (project) |


## Tests

Backend (needs `db` and `redis` running; uses the `solarmatch_test` database and Redis database 15):

```bash
uv run pytest
```

- two accepts at the same moment: exactly one wins (`test_concurrent_accepts_produce_one_winner`);
- an edit or withdraw racing an accept: one clean outcome (`test_change_racing_accept_has_one_outcome`);
- a quote changed since the homeowner saw it can't be accepted
  (`test_accept_refused_if_quote_changed_since_seen`);
- accepting closes the project and declines the other quotes
  (`test_accept_closes_project_and_declines_others`);
- only the accepted installer sees the street address
  (`test_address_revealed_only_to_accepted_installer`).

Frontend (Vitest, no backend needed):

```bash
cd frontend
npm run test:run
```

## Lint and format

Backend (Ruff):

```bash
uv run ruff check .      # lint
uv run ruff format .     # format
```

Frontend (oxlint, ESLint, Prettier, vue-tsc):

```bash
cd frontend
npm run lint             # oxlint + ESLint, fixes what it can
npm run format           # Prettier
npm run type-check       # TypeScript
```
