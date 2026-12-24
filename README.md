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

The seed adds these accounts; every one uses the password `Solar2026!`.

| Email | Name | Role |
|---|---|---|
| `hannah@example.com` | Hannah Rivera | homeowner |
| `marcus@example.com` | Marcus Chen | homeowner |
| `sales@sunrisesolar.example` | Sunrise Solar Co. | installer |
| `hello@brightpeak.example` | Bright Peak Energy | installer |

There are few houses and quotes for the start.


## Tests

Backend (needs `db` and `redis` running; uses the `solarmatch_test` database and Redis database 15):

```bash
uv run pytest
```

5 tests (pytest reports 6, because one runs twice):

- five accepts on the same house at the same moment, in real threads: exactly one wins, four get 409
  (`test_concurrent_accepts_produce_one_winner`);
- an edit or a withdraw racing an accept, run once for each: one succeeds, the other gets 409
  (`test_change_racing_accept_has_one_outcome`);
- a quote changed since the homeowner saw it gives 409 `quote_changed`, and the fresh version can then be accepted
  (`test_accept_refused_if_quote_changed_since_seen`);
- accepting closes the project and declines the other quotes
  (`test_accept_closes_project_and_declines_others`);
- only the accepted installer sees the street address
  (`test_address_revealed_only_to_accepted_installer`).

Frontend (Vitest, no backend needed; the API is faked):

```bash
cd frontend
npm run test:run
```

7 tests in `frontend/src/views/__tests__/`:

- `CompareQuotesView.spec.ts`: a changed quote shows the old and new price and is accepted only after a new confirmation; "Back to quotes" accepts nothing;
- `ConcurrentRequests.spec.ts`: two tabs accept two different quotes; the slower tab learns which one really won;
- `ProjectQuoteView.spec.ts`: a quote sent to a house that just closed gets 409, the form closes and a popup shows; the same when the house is no longer visible (404);
- `WithdrawClosedHouse.spec.ts`: no Withdraw button on a closed house; a withdraw refused because the house closed meanwhile, and the page catches up.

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

# Decisions, future ideas, time and ai

## Decisions

- Every decision in this code is mine. I started by modeling the database: the tables and how they connect.
- The database has 3 tables: `users`, `houses` and `quotes`. Homeowners and installers are both stored in `users`, because they share the same data and differ only by `role`. Houses and quotes hold different data, so each has its own table.
- I chose session tokens stored in Redis over JWT because I needed to be able to revoke a session instantly. Logging out, a new login, or a stolen token just deletes the key in Redis. SolarMatch has a single backend and a simple database, so stateless verification brings nothing here. Redis is also used for rate limiting, and it deletes expired keys on its own.
- The main thing in this project is row locking in the database. When two requests for the same house arrive at the same time (for example, accepting a quote while the installer edits it), each one first locks that house's row with `SELECT … FOR UPDATE`. The second request waits for the first to finish, then re-checks the current state, so only one outcome wins.
- As a second safety net, the `quotes` table has a partial unique index on `house_id` where `status = 'accepted'`. A house can have many quotes, but the database will never allow more than one accepted quote for the same house. Even if the code had a bug, the database would still reject it.
- Locking only covers requests that arrive at the same moment, not a stale screen. The owner might open the page, the installer might edit the price a few minutes later, and then the owner clicks Accept on the old price. To stop that, every quote has an `updated_at`, and the accept request sends it back as `expected_updated_at`: the version the owner saw. After locking the house, the backend compares the two values. If they differ, it refuses with 409 `quote_changed`, and the frontend shows a popup with the old and new values, so the owner only ever accepts a price they have actually seen.
- New features are popups that happens when there has been a change on the quotes and homeowner wants to accept without changes being seen. Popup gives them information that a quote has been changed and makes them look. Also a popup when a quote has been submitted but in the meantime homeowner accepted other quote. 
- On the frontend I have only 7 tests, for the hard cases: what the user sees when something changed in the meantime. The API is faked, so they run without a backend.
  - a changed quote shows the old and new price, and is accepted only after a new confirmation; "Back to quotes" accepts nothing;
  - the homeowner accepts two different quotes in two tabs: the slower tab learns which one really won;
  - an installer sends a quote to a house that just closed: 409, the form closes and a popup shows, also when the house is no longer visible (404);
  - withdraw on a closed house: no Withdraw button, and if the house closes while the page is open, the withdraw is refused and the page catches up.
  - added pagination

## Future ideas

- Have some monitoring system and logs, so everything is being covered and watched.
- For this project in future, I would create to have notifications. Every user gets notification.
- Put all as a mobile apps.
- Create more tests, described in `TEST_PLAN.md`.
- Have new features:
  - calculation, after how many years one quotes solar panels will pay off, if we watch current electricity bill
  - like adding new types of properties, not just houses; 
  - have a page where you can see the winner, but only the installer whose quotes were not accepted;
  - input `valid_until`, every quote should have `valid_until` so it wouldn't be indefinitely;
  - adding satisfaction, like having stars or grades, only homeowners who has at least one quote accepted  can enter this.

- Email confirmation not just only notifications.
- DB should save all changes, so a user can see history, like for price changing.
- Now is one session per user, in future adding more session in more uredjaja

## Time and ai

Honestly I am not sure the right time calculation, however I think it is around 7 hours. I have worked on this whenever I had time. However I have a lot of ideas and what to do next, so for a good bulletproof project, it would require more time.

Regarding usage of AI, I will be completely honest, I have used it to write tests and code in frontend and partially in backend. Giving him instructions on how to do something and where so it would be faster than me looking on syntax for everything. I know my code and my logic, and I think of AI as a tool to do things faster, not instead of me, replacing me.


# Summary

This was fun building and understanding the system, I had to learn something new, remember few things and have my logic and ideas implement. I just wanted to say thank you for this opportunity and I hope you liked it. 