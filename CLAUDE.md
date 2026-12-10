# CLAUDE.md

Product-selling platform: a Flutter mobile app (iOS + Android, top priority) and a Next.js web app sharing one FastAPI backend. PostgreSQL 16, Redis 7, Docker Compose, on Ubuntu 24.04. **No PHP.**

**Read [docs/source-of-truth.md](docs/source-of-truth.md) before any change.** It defines the entities, the API contract and the development rules, and it wins any conflict.

## Layout
- `backend/`: FastAPI, SQLAlchemy 2, Alembic, arq workers. Committed `openapi.json` is the contract.
- `web/`: Next.js 16 (TS, Tailwind 4) storefront as a BFF: tokens only in httpOnly cookies, browser calls `/api/*` on its own origin. Types generated from `backend/openapi.json` (`npm run gen:api`); `npm run lint`, `typecheck` and `build` must pass.
- `mobile/`: Flutter 3.50 + Riverpod 3 + go_router; Dio client generated from `backend/openapi.json` into `mobile/packages/storefront_api` (`./tool/gen_api.sh`; never hand-edit). `flutter analyze` and `flutter test` must pass. Running on a phone: `mobile/README.md`.
- `docs/`: source of truth, design system (`docs/design-system.md`: use its tokens for any UI) and ADRs.

## SOT maintenance (strict, see SOT §6)
- If a task changes architecture, DB entities or columns, API endpoints or schemas, the auth or payment flow, or a folder convention, **update `docs/source-of-truth.md` in the same task** and add a dated entry to its `## Progress & Decisions Log`.
- If a request **conflicts** with the SOT, **stop and ask** before touching the SOT or the code.
- Money is always integer **minor units** (paise for INR, cents for USD) with an explicit `currency`. The default currency is **INR (confirmed)**. Confirm with the owner before changing it.
- India only, single seller. Prices are GST-inclusive, and GST is split CGST+SGST or IGST by place of supply (SOT §3 "GST"). Payments are Razorpay + COD; local dev and tests use the built-in **simulated** provider (`PAYMENT_PROVIDER=simulated`, no keys), which is refused in staging and production (SOT §3 "payments"). Checkout rules are provisional settings: COD max ₹2,000, 15-min stock hold for online orders, pan-India. Sign-in is **email OTP** for now (no passwords); mobile OTP (MSG91/DLT) is deferred (SOT §4 "Auth").

## Non-negotiables
- Make small, surgical edits. No unrequested rewrites, refactors, renames or dependency bumps.
- Validate strictly: Pydantic `strict=True, extra="forbid"`, plus DB constraints. Never trust client prices or totals.
- IDs are UUIDs. Timestamps are UTC.
- All errors use the `{"error": {code, message, details, request_id}}` envelope.
- `Idempotency-Key` is required on order, payment, cancel, refund and admin order-action POSTs.
- Admin routes live under `/api/v1/admin/*` and depend on `require_admin` (`403 admin_required`); roles: SOT §3 users "Roles".
- Online payment status (Razorpay or simulated) changes only via verified, deduplicated webhooks; the simulated checkout page goes through the same webhook handler. COD is settled on cash collection.
- API changes regenerate `backend/openapi.json` in the same change. Never hand-edit generated clients.
- Migrations are append-only. Every behavior change gets a test.
