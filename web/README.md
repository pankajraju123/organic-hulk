# Web storefront (Next.js)

Next.js 16 (App Router, TypeScript, Tailwind CSS 4) acting as a backend-for-frontend: the browser
only talks to this app; route handlers call the FastAPI backend and keep tokens in httpOnly
cookies. Rules: [`../docs/source-of-truth.md`](../docs/source-of-truth.md) §4 "Web app".
Design tokens: [`../docs/design-system.md`](../docs/design-system.md).

## Run (local)

```bash
# 1. API on 127.0.0.1:8000 (see backend/README.md), with sample products:
cd backend && .venv/bin/python -m app.seed

# 2. Web on http://localhost:3000
cd web
npm install
cp .env.example .env.local      # optional; defaults to API_BASE_URL=http://127.0.0.1:8000
npm run dev
```

Sign in with any email: the 6-digit code is printed in the **API** terminal
(`DEV EMAIL OTP for …`). "Pay online" opens the simulated gateway in a pop-up.

## Checks

```bash
npm run lint && npm run typecheck && npm run build
npm run gen:api     # after any backend/openapi.json change; never edit src/lib/api/schema.d.ts
```
