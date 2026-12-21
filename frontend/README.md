# SolarMatch Frontend

Vue 3 SPA (Vite, TypeScript, Vue Router, Pinia, Composition API) for SolarMatch.
The backend (FastAPI) is in the repo root, one folder up; its [README](../README.md) has the
demo logins and how to run everything with Docker.

## Getting started

Start the backend first (see the root README), then:

```bash
npm install
npm run dev        # http://localhost:5173, /api is forwarded to http://127.0.0.1:8000
```

## Test

```bash
npm run test:run   # Vitest, once
npm test           # Vitest, watch mode
```

## Lint and format

```bash
npm run lint         # oxlint + ESLint, fixes what it can
npm run format       # Prettier
npm run type-check   # TypeScript
npm run build        # type check + production build
```
