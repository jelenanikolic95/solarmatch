# SolarMatch

FastAPI backend for SolarMatch, a marketplace where homeowners get and compare solar installation quotes.
The frontend (Vue 3) is in [`frontend/`](frontend/README.md).

## Run everything in Docker

Database, backend and frontend with one command:

```bash
cp .env.example .env   # once; then fill in every value
docker compose up --build
```

- App: http://localhost:3000 (another port: `FRONTEND_PORT=3001 docker compose up --build`)
- API docs: http://localhost:3000/docs
- On start the backend runs the migrations and adds the demo users and houses
  (every demo account logs in with the password `Solar2026!`, e.g. `hannah@example.com`).
- After changing code, run `docker compose up --build` again. Stop with `docker compose down`
  (the data stays; `docker compose down -v` also deletes the database).

## Getting started (local development)

```bash
uv sync
cp .env.example .env   # then fill in every value; ask a teammate for them
docker compose up -d --wait db redis   # PostgreSQL 17 on 5432, Redis on 6380
uv run alembic upgrade head   # create the tables
uv run python -m app.seed     # demo users and houses, password Solar2026! (safe to re-run)
uv run uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000/api/health
- Docs: http://127.0.0.1:8000/docs

## API

| Method | Path | Who | What it does |
|---|---|---|---|
| POST | `/api/houses` | homeowner | add a house (project) |
| GET | `/api/houses/mine` | homeowner | their houses, with quote counts |
| GET | `/api/houses/mine/{id}` | homeowner | one of their houses |
| GET | `/api/houses/{id}/quotes?sort=total_price\|price_per_watt\|warranty` | homeowner | compare quotes on their house (withdrawn ones excluded) |
| POST | `/api/quotes/{id}/accept` | homeowner | accept a quote → house `closed`, other pending quotes `declined`; again → 409. Required body `{"expected_updated_at": ...}` (the quote's `updated_at` as shown; missing → 422): if the installer changed it since → 409 with `"code": "quote_changed"` |
| GET | `/api/houses/open?state=CA` | installer | open projects, optional state filter, **no address** |
| GET | `/api/houses/{id}` | installer | one project; address only if their quote was accepted |
| POST | `/api/houses/{id}/quotes` | installer | submit a quote (more than one allowed); closed project → 409 |
| GET | `/api/quotes/mine` | installer | all their quotes and their status |
| PUT | `/api/quotes/{id}` | installer | edit their own quote while it is pending; otherwise → 409 |
| POST | `/api/quotes/{id}/withdraw` | installer | withdraw their own quote while it is pending; the homeowner no longer sees it |
| POST | `/api/auth/register` | anyone | create an account (`name`, `email`, `password`, `role`) and log in |
| POST | `/api/auth/login` | anyone | log in; ends the user's previous session |
| POST | `/api/auth/refresh` | anyone | swap the refresh cookie for a new token pair |
| POST | `/api/auth/logout` | anyone | end the session and clear the cookies |
| GET | `/api/me` | logged in | the current user |

Validation errors (422) look like
`{"detail": "Some values are invalid", "errors": [{"field": "total_price", "message": "Input should be greater than 0"}]}`.

### Login

Sessions are kept in **Redis**, with opaque tokens (32 random bytes) instead of JWTs, so a
session can be ended at once by deleting its keys. Details in `app/services/sessions.py`.

| | Lifetime | Where |
|---|---|---|
| Access token | 15 minutes | cookie `sm_access` (path `/api`), sent with every API call |
| Refresh token | 7 days, renewed on every use | cookie `sm_refresh` (path `/api/auth`), used once |

- Both cookies are `httpOnly` (JavaScript can't read them) and `SameSite=Lax` (no CSRF).
  They are `Secure` (HTTPS only) unless `COOKIE_SECURE=false`, which local development needs.
- When the access token expires, the frontend calls `/api/auth/refresh` and repeats the request.
  Each refresh gives a new pair and a new 7 days: using the app once a week keeps you logged in.
- One session per user: logging in again (e.g. on another device) ends the previous session.
- Logout deletes the session from Redis right away.
- Passwords are stored as bcrypt hashes. A new password needs at least 7 characters, an
  uppercase letter and a symbol.
- A wrong email and a wrong password get the same answer, in the same time.
- Attempt limits (counters in Redis, `app/services/rate_limit.py`), answered with 429 and
  `Retry-After`:
  - login: 5 failures per email + IP, 20 per email, 20 per IP, all per 15 minutes.
    A successful login resets the email + IP counter.
  - sign-up: 10 attempts per IP per hour.
- Behind nginx the client IP comes from `X-Forwarded-For`, which nginx overwrites with the real
  address; uvicorn trusts it only from `FORWARDED_ALLOW_IPS`.
- API clients may send `Authorization: Bearer <access token>` instead of the cookie.

## Database (PostgreSQL) and Redis

- Runs in Docker (`docker-compose.yml`): the `solarmatch` database and, for tests, `solarmatch_test`.
- The connection is configured in `.env` (`DATABASE_URL`, `TEST_DATABASE_URL`).
- Migrations (Alembic):
  - after changing a model: `uv run alembic revision --autogenerate -m "description"` (review the generated file!)
  - apply: `uv run alembic upgrade head`
  - roll back one: `uv run alembic downgrade -1`
- Console: `docker exec -it solarmatch-db psql -U solarmatch`
- Redis (sessions): `docker exec -it solarmatch-redis redis-cli` (e.g. `KEYS sm:*`).
  Tests use Redis database 15 and empty it, so run them with Redis up.

## Tests

```bash
uv run pytest
```

A few tests for the tricky cases, against the real database:

- two accepts at the same moment: exactly one wins (`test_concurrent_accepts_produce_one_winner`);
- an edit or withdraw racing an accept: one clean outcome (`test_change_racing_accept_has_one_outcome`);
- a quote changed since the homeowner saw it can't be accepted
  (`test_accept_refused_if_quote_changed_since_seen`);
- accepting closes the project and declines the other quotes
  (`test_accept_closes_project_and_declines_others`);
- only the accepted installer sees the street address
  (`test_address_revealed_only_to_accepted_installer`).

Shared sample data and helpers (`HOUSE`, `QUOTE`, `make_user`, `as_user`, `create_house`,
`send_quote`…) are in `tests/support.py`; fixtures (`client`, `db`, `redis`, `homeowner`,
`installer`…) in `tests/conftest.py`. A new test file should import from there, not from
another test file.

## Code style

[Ruff](https://docs.astral.sh/ruff/) checks and formats the code (settings in `pyproject.toml`):

```bash
uv run ruff check --fix .   # lint, with safe fixes
uv run ruff format .        # format
```

In VS Code, install the recommended extensions (Ruff, Python): files are then formatted and
their imports sorted on save (`.vscode/settings.json`).

## How to add…

### A field (e.g. a new column on houses)

1. **Model**: add the column in `app/models/` (with a `CheckConstraint` if some values make
   no sense, like a negative price).
2. **Migration**: `uv run alembic revision --autogenerate -m "add <field> to houses"`, read
   the generated file, then `uv run alembic upgrade head`.
3. **Schemas**: add it to the input schema (`…Create`, with its validation) and/or the output
   schemas (`…Out`) in `app/schemas/`. Only fields in an `…Out` schema reach the client, so a
   private value (like the street address) stays out of the public one.
4. **Services**: only if the field changes a rule (who sees it, what is allowed).
5. **Tests**: add the value to `HOUSE`/`QUOTE` in `tests/support.py` if it is required, and a
   test for its validation. Run `uv run pytest`.
6. **Frontend**: run `npm run gen:api` there (see its README). Its type check then points to
   every form that is missing the field.

### An endpoint

1. Schemas for the body and the answer in `app/schemas/`.
2. The logic in `app/services/` (raise `NotFoundError`, `ConflictError`… from
   `app/services/errors.py`; they become clean JSON errors).
3. The route in `app/api/routes/`; use `Homeowner`, `Installer` or `CurrentUser` from
   `app/api/deps.py` to require a login and a role.
4. Tests in `tests/test_api_*.py`, including "the wrong role gets 403" and "someone else's
   data gets 404".
5. Add a line to the API table above, then `npm run gen:api` in the frontend.

## Structure

```
app/
  main.py          # creates the FastAPI app
  core/config.py   # settings (.env)
  api/router.py    # main router
  api/routes/      # endpoints
  api/deps.py      # current user and role checks
  schemas/         # Pydantic schemas (request/response)
  db/              # SQLAlchemy Base and session (get_db)
  models/          # database models (User, House, Quote)
  services/        # business logic (who sees what, closed projects…)
  seed.py          # demo data
migrations/        # Alembic migrations
tests/
```
