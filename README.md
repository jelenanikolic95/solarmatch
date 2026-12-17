# SolarMatch Frontend

Vue 3 SPA (Vite, TypeScript, Vue Router, Pinia, Composition API) for SolarMatch.
The backend (FastAPI) lives in a separate repo: `solarmatch`.

## Getting started

```bash
npm install
npm run dev
```

- App: http://localhost:5173
- In dev mode Vite forwards `/api` calls to the backend at `http://127.0.0.1:8000`
  (see `server.proxy` in `vite.config.ts`), so the backend needs to be running too.
- Backend on another port: `API_TARGET=http://127.0.0.1:8001 npm run dev`

## Docker

`Dockerfile` builds the app and serves it with nginx, which also forwards `/api` to the backend
(`nginx/default.conf`). Security headers (CSP, X-Frame-Options and others) are in
`nginx/security-headers.conf` and `nginx/csp.conf`. It is started from the backend repo with `docker compose up --build`
(see its README): the app is then at http://localhost:3000.

## Pages

| Path | Who | What |
|---|---|---|
| `/` | everyone | home |
| `/login`, `/register` | logged out | log in, create an account |
| `/homes` | homeowner | my houses |
| `/homes/new` | homeowner | add a house |
| `/homes/:id?sort=price_per_watt` | homeowner | compare quotes side by side + accept one |
| `/projects?state=CA` | installer | open projects, filtered by state |
| `/projects/:id?edit=12` | installer | project details + submit a quote; edit or withdraw pending ones |
| `/quotes` | installer | my quotes and their status; edit or withdraw pending ones |

**Login:** `/login` and `/register`. The backend keeps the session in httpOnly cookies, so the
app never sees or stores a token. `src/api/client.ts` renews an expired access token by itself
(one `/api/auth/refresh` call, shared by parallel requests); if that fails, the user is sent to
the login page. `src/stores/auth.ts` holds the logged-in user. Demo accounts (from the backend
seed) use the password `Solar2026!`, e.g. `hannah@example.com` or `sales@sunrisesolar.example`.

## Commands

- `npm run build`: type-check + production build into `dist/`
- `npm run lint`: oxlint + ESLint
- `npm run format`: Prettier

## Structure

```
src/
  api/        # HTTP client (client.ts) and backend calls (endpoints.ts)
  types/      # TypeScript types for the API
  lib/        # formatting (money, dates), list of US states
  stores/     # Pinia stores
  router/     # Vue Router routes
  views/      # pages (routes)
  components/ # components (HouseIcon, QuoteCard, HeroIllustration…)
  assets/     # global styles (main.css: colors and design)
```
