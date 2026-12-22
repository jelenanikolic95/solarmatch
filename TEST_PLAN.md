# Test plan

What we test today, what we should test next, and how. Tests should cover the cases where the
app can really go wrong: races, money, privacy and permissions. Simple reads don't need them.

## Today

What it covers |

Backend integration | pytest, 5 tests: concurrent accepts, an edit or withdraw racing an accept, accepting a changed quote, accepting closes the project, address privacy

Frontend components | Vitest, 7 tests: the "quote changed" dialog, two tabs accepting different quotes, a project closing while an installer writes a quote, withdrawing on a closed house

Not covered yet: login and sessions, rate limits, input validation, role checks, the full flow
in a real browser, and anything manual.

## Priorities in testing order

1. **Auth and sessions.** Every request depends on them, and a bug here is a security bug.
2. **Permissions and privacy.** Who may see or change what, for every endpoint.
3. **End-to-end happy path.** One homeowner and two installers, from sign-up to an accepted quote.
4. **Validation and money.** Bad input gets a 422 with a clear message, never a 500. Prices are exact.
5. **Everything else** below, as time allows.

## Next tests and why

Tests and why

- Login, logout, refresh: a refresh token works once, logout revokes it right away. Every request depends on the session; a bug here is a security bug.

- Rate limits on login and register, and 503 when Redis is down. Stops password guessing; with Redis down the app must refuse, not let everyone in.

- Permissions matrix: every endpoint as guest, homeowner, installer, other owner (401 / 403 / 404). One test catches a missing guard on any new endpoint.

- Money: price per watt rounding, prices stored to the cent. Homeowners compare quotes by these numbers.

- Migrations: upgrade, downgrade, upgrade, and autogenerate finds nothing. A broken migration stops the deploy.


## 3. Frontend component tests

Vitest with `@vue/test-utils`, with API calls mocked. A test renders one page or component and
checks what the user sees.

- Login and register - A wrong password shows the error from the backend, a weak password shows the rules, and a successful login goes to the right page for the role.

- New house form - Required fields, a ZIP with exactly 5 digits, and a 422 from the backend shown next to the right field.

- Quote form - Prices and kW above 0, the button disabled while sending, so a double click sends one quote.

- Compare table - Sorting by price, price per watt and warranty, and the "Lowest" tag only on pending quotes.

- Out-of-order responses - A slow old answer never overwrites a newer one, for example when the sort is changed quickly.

- Router guards - A guest goes to login, an installer can't open homeowner pages, and a homeowner can't open installer pages.

- Error states - Backend down, a 500 or a 503: a clear message and a way to retry, no frozen buttons.

## End-to-end flows (Playwright, full Docker stack)

- Happy path -  A homeowner registers and adds a house. Two installers send quotes. The homeowner compares them, accepts one, the other is declined, the house is closed, and only the accepted installer sees the address.

- Quote changed - The homeowner opens the compare page; in a second browser the installer changes the price; Accept shows the old and new price, and the new one is accepted after confirming.

- House closes while the installer writes - The installer fills the form; the homeowner accepts another quote; Send gets the "no longer available" popup.

- Session - Log in, wait for the access token to expire, keep working without logging in again, after logout the back button shows no private data.

- Rate limit - Wrong password six times: the message says to wait, and a correct login works again later.


## Manual checks before release

- `docker compose up --build` on a clean machine: migrations, seed and all four demo logins work.

- The whole happy path by hand, as one homeowner and two installers.

- Two browsers at once: accept in one while the installer edits or withdraws in the other.

- Odd input: very long text, emoji, a price with many decimals, a ZIP with letters.

- Chrome, Firefox, Safari, and a phone (iOS Safari, Android Chrome).

- Security headers present (CSP, X-Frame-Options), cookies `HttpOnly` and `Secure` in production.

## 6. Security

- tests for calling api without the frontend

- test what header needs to have

## 7. Running everything in CI

A GitHub Actions workflow on every pull request, in this order (fast checks first):

- Lint and format: `ruff check`, `ruff format --check`, `npm run lint`, `npm run type-check`.

- Unit and component tests: `npm run test:run`, plus the backend unit tests.

- Backend integration tests with PostgreSQL and Redis as service containers. The values from
   `.env.example` are set as CI secrets.

- Migration check (upgrade, downgrade, upgrade, and autogenerate finds nothing).

- E2E tests against `docker compose up`, on the main branch or before a release.

- `pip-audit` and `npm audit`.

A pull request can be merged only when all of these pass.

