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

## Commands

- `npm run build`: type-check + production build into `dist/`
- `npm run lint`: oxlint + ESLint
- `npm run format`: Prettier

## Structure

```
src/
  api/        # HTTP client for the backend
  stores/     # Pinia stores
  router/     # Vue Router routes
  views/      # pages (routes)
  components/ # components
```
