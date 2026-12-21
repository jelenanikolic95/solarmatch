# SolarMatch Frontend

Vue 3 SPA (Vite, TypeScript, Vue Router, Pinia, Composition API) for SolarMatch.
The backend (FastAPI) is in the repo root, one folder up.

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
`nginx/security-headers.conf` and `nginx/csp.conf`. It is started from the repo root with `docker compose up --build`
(see the [root README](../README.md)): the app is then at http://localhost:3000.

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
- `npm run gen:api`: regenerate `src/types/schema.ts` from the backend's OpenAPI schema
  (backend running on :8000; or from a file: `API_SCHEMA=openapi.json npm run gen:api`)

## API types

`src/types/schema.ts` is **generated** from the backend, so never edit it by hand.
`src/types/api.ts` gives its types short names (`OwnerHouse`, `Quote`…) and defines the form
types (`HouseFormData`…), whose empty values (`''`, `null`) differ from what the API accepts.
Each form type is checked against the API: if the backend adds, renames or removes a field,
`npm run build` fails at that form until it is updated.

## How to add…

### A field

1. Add it in the backend (see the backend README) and run `npm run gen:api`.
2. `npm run build` now fails at the form types in `src/types/api.ts` that miss it: add it
   there, and to the form's empty values (e.g. `emptyForm()` in `QuoteForm.vue`).
3. Add the input to the form (`NewHouseView.vue`, `QuoteForm.vue`, `RegisterView.vue`),
   copying a neighbouring `.field` block. Errors from the backend show up by themselves
   under `errors.<field>`.
4. Show it where it is read (e.g. `QuoteCard.vue`, `QuoteCompareTable.vue`).

### A page

1. If it needs data the app doesn't load yet, add the call in `src/api/endpoints.ts`.
2. Create `src/views/<Name>View.vue`. Start from a similar page, and keep it short by putting
   larger parts in `src/components/`.
3. Add the route in `src/router/index.ts`, with `meta.role` (`homeowner` / `installer`) if only
   that role may open it, and `meta.title` for the browser tab.
4. Link to it from `src/components/AppHeader.vue` if it belongs in the menu.
5. Add a line to the Pages table above.

### Building blocks

- `useFormSubmit()` (`src/composables/`): errors per field, the form message and the
  "saving" flag for any form that sends data.
- `BaseDialog`: a modal with a title and buttons (see `WithdrawQuoteDialog.vue`).
- `PasswordInput`: a password field with Show/Hide.
- `AuthCard`: the frame of the login and sign-up pages.
- Global CSS classes in `src/assets/main.css`: `.card`, `.btn-*`, `.field`, `.input`,
  `.alert-*`, `.badge-*`, `.form-actions`, `.back-link`, `.sr-only`…

## Structure

```
src/
  api/        # HTTP client (client.ts) and backend calls (endpoints.ts)
  types/      # API types: schema.ts (generated) and api.ts (short names, form types)
  composables/ # reusable logic (useFormSubmit)
  lib/        # formatting (money, dates), list of US states, quote sort options
  stores/     # Pinia stores
  router/     # Vue Router routes
  views/      # pages (routes)
  components/ # components (HouseIcon, QuoteCard, HeroIllustration…)
  assets/     # global styles (main.css: colors and design)
```
