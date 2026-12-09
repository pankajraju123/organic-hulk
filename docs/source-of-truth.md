# Source of Truth

This is the authoritative reference for the product-selling platform. If code and this document disagree, the code is wrong or this document must be updated in the same change. **Do not change a contract silently.**

---

## 1. Stack

| Layer | Choice | Notes |
|---|---|---|
| Host OS | Ubuntu 24.04 LTS | Docker Engine + Compose plugin |
| Backend API | **FastAPI** (Python 3.12) | Pydantic v2 (strict), async SQLAlchemy 2.x, Alembic |
| Background jobs | arq (Redis-backed) | Webhook processing, reservation expiry, emails |
| Database | **PostgreSQL 16** | Single source of truth for all state |
| Cache / queues | **Redis 7** | Rate limits, job queue, short-lived caches. Never the only copy of business data. |
| Web frontend | Next.js (TypeScript) | Types generated from OpenAPI (`openapi-typescript`) |
| Mobile | **Flutter** (iOS + Android), **Riverpod** | Dio client generated from OpenAPI |
| Local orchestration | Docker Compose | `db`, `redis`, `api`, `worker`, `web`. **Local-only:** published ports bind to `127.0.0.1`; `.env` is git-ignored, and only `.env.example` (placeholders) is committed. |
| Language ban | **No PHP** anywhere in the project | |

**Why FastAPI over NestJS:** the OpenAPI spec is the only contract that Flutter (Dart) and web (TS) can share. FastAPI derives it directly from the Pydantic models that validate requests, so it cannot drift from the code. NestJS would only win if we wanted to share TS types with the web app, which does not help mobile, and it needs more decorators to keep its OpenAPI output accurate.

**Why Riverpod over BLoC:** less boilerplate, compile-time-safe providers, and easy to test and override. Use `AsyncNotifier` for feature state.

---

## 2. Repository layout (monorepo)

```
/
├── CLAUDE.md
├── README.md
├── .gitignore
├── docker-compose.yml           # postgres:16 + redis:7 (app services added later)
├── .env.example                 # never commit real .env
├── docs/
│   ├── source-of-truth.md       # this file
│   └── adr/                     # architecture decision records (NNNN-title.md)
├── backend/
│   ├── pyproject.toml
│   ├── Dockerfile
│   ├── alembic/                 # migrations (append-only)
│   ├── openapi.json             # committed spec snapshot, regenerated on API change
│   ├── scripts/export_openapi.py  # write / --check openapi.json
│   ├── app/
│   │   ├── main.py              # app factory, lifespan (engine + redis), routers
│   │   ├── config.py            # pydantic-settings, env vars + repo-root .env
│   │   ├── core/                # errors, request id, security, idempotency, logging
│   │   ├── db/                  # session, base model
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/             # Pydantic request/response models
│   │   ├── services/            # business logic (no HTTP concerns)
│   │   ├── api/deps.py          # shared dependencies (engine, redis)
│   │   ├── api/v1/              # routers only: parse → call service → serialize
│   │   └── workers/             # arq tasks
│   └── tests/
├── web/
│   ├── package.json
│   └── src/ (app/, lib/api/ ← generated client)
└── mobile/
    ├── pubspec.yaml
    └── lib/
        ├── core/                # api client (generated), auth, routing, theme
        └── features/<feature>/{data,domain,presentation}/
```

---

## 3. Core entities

Conventions for all tables:
- `id` is a **UUID** (v7 preferred). Never expose sequential integer IDs.
- Every table has `created_at` and `updated_at` (`timestamptz`, UTC).
- **Money** is stored as an `integer` amount in **minor currency units** plus a `currency` (ISO 4217, `char(3)`). Never use floats or decimals of major units.
  - Every column or field ending in `_amount` holds **minor units**: paise for INR (₹1 = 100 paise), cents for USD. `price_amount = 49900` with `currency = "INR"` means ₹499.00.
  - Conversion to major units happens **only** for display in web and mobile, never in the API or the DB.
  - **Default currency: `INR`** (**confirmed 2026-12-09**). Single-currency at launch, but `currency` is always stored and returned.
- Enforce invariants in the DB (FKs, `CHECK`, `UNIQUE`), not only in code.
- Soft-delete (`deleted_at`) applies only to `products` and `product_variants`. Everything else is never deleted or is hard-deleted by policy.

### users
| Field | Type | Rules |
|---|---|---|
| email | citext | unique, required |
| password_hash | text | argon2id, never returned by the API |
| full_name | text | |
| role | enum `customer`, `admin` | default `customer` |
| is_active | bool | |
| email_verified_at | timestamptz null | |

### products
| Field | Type | Rules |
|---|---|---|
| slug | text | unique, URL-safe |
| title | text | required |
| description | text | |
| status | enum `draft`, `active`, `archived` | only `active` is visible to customers |
| deleted_at | timestamptz null | |

### product_variants
The **sellable unit**. Carts, inventory and orders always reference a variant, never a product.
| Field | Type | Rules |
|---|---|---|
| product_id | FK → products | |
| sku | text | unique |
| name | text | e.g. "Red / L" |
| options | jsonb | e.g. `{"color":"red","size":"L"}` |
| price_amount | int | `>= 0`, minor units |
| currency | char(3) | |
| is_active | bool | |
| deleted_at | timestamptz null | |

### inventory
One row per variant (single warehouse for now).
| Field | Type | Rules |
|---|---|---|
| variant_id | FK → product_variants | unique |
| on_hand | int | `>= 0` |
| reserved | int | `>= 0`, `reserved <= on_hand` |

- `available = on_hand - reserved` (computed, never stored).
- All changes use `SELECT ... FOR UPDATE` on the row inside a transaction.
- Stock is **reserved** when an order is placed (`pending_payment`). It is **committed** (`on_hand -= qty`, `reserved -= qty`) when payment succeeds, and **released** on cancel, payment failure or expiry.

### carts / cart_items
| carts | Rules |
|---|---|
| user_id | FK, nullable (guest carts identified by a `cart_token`) |
| status | enum `active`, `converted`, `abandoned` |
| currency | char(3) |

| cart_items | Rules |
|---|---|
| cart_id, variant_id | unique together |
| quantity | `> 0` |

- Carts do **not** reserve stock. Prices are always re-read from the variant and never trusted from the client.

### orders / order_items
| orders | Rules |
|---|---|
| number | human-readable, unique (e.g. `ORD-2026-000123`) |
| user_id | FK |
| status | see state machine below |
| subtotal_amount, tax_amount, shipping_amount, total_amount | int, minor units |
| currency | char(3) |
| shipping_address, billing_address | jsonb snapshot |
| idempotency_key | text, unique per user |
| reservation_expires_at | timestamptz |

| order_items | Rules |
|---|---|
| order_id, variant_id | |
| sku, title, unit_price_amount | **snapshotted** at order time and immutable |
| quantity | `> 0` |
| line_total_amount | `unit_price_amount * quantity` |

**Order state machine** (transitions only through the service layer):
```
pending_payment → paid → fulfilled → (refunded | partially_refunded)
pending_payment → cancelled            (user cancel / payment failed / reservation expired)
paid            → cancelled → refunded
```

### payments
| Field | Type | Rules |
|---|---|---|
| order_id | FK | an order can have multiple attempts |
| provider | text | e.g. `stripe` |
| provider_payment_id | text | unique per provider |
| status | enum `requires_action`, `processing`, `succeeded`, `failed`, `refunded`, `partially_refunded` | |
| amount, currency | | must equal the order total at creation |
| raw_last_event | jsonb | |

- The **webhook is authoritative** for payment status. A client-side "success" callback never marks an order paid.

### webhook_events (inbound)
| Field | Type | Rules |
|---|---|---|
| provider | text | |
| provider_event_id | text | **unique (provider, provider_event_id)** for dedupe |
| event_type | text | |
| payload | jsonb | raw body, stored before processing |
| signature_verified | bool | unverified events are rejected (400), never processed |
| status | enum `received`, `processed`, `failed`, `ignored` | |
| attempts | int | |
| processed_at | timestamptz null | |
| last_error | text null | |

Flow: verify the signature, insert the row (a duplicate returns 200 and does nothing), enqueue an arq job, return `200` fast. The job is idempotent and safe to retry.

---

## 4. API contract rules

### General
- REST over HTTPS with JSON bodies. Base path `/api/v1`. Breaking changes require `/api/v2`.
- JSON keys are `snake_case`. Timestamps are ISO 8601 UTC (`2026-12-09T13:00:00Z`).
- Money is serialized as `{"amount": 49900, "currency": "INR"}`, where `amount` is in minor units (paise). Never send major-unit numbers or formatted strings.
- Resource IDs are UUID strings.
- Lists use cursor pagination: `?limit=20&cursor=...`, and the response is `{"data": [...], "next_cursor": "..." | null}`. Max `limit` is 100.
- Single resources are returned as the object itself (no wrapper).
- Auth: `Authorization: Bearer <access_token>`. Access tokens are short-lived JWTs (15 min). Refresh tokens are opaque, rotated and revocable. Mobile stores them in secure storage; web uses httpOnly cookies via the web server.
- Every response includes an `X-Request-ID` header. It is echoed if the client sent one that matches `[A-Za-z0-9._-]{1,128}`; otherwise the server generates one.
- `GET /api/v1/health`: no auth. Returns `200 {"status":"ok","checks":{"postgres":"ok","redis":"ok"}}`, or `503` `service_unavailable` with `details[].field` naming each unreachable dependency. Each check has a timeout of `HEALTH_CHECK_TIMEOUT_SECONDS` (default 2s).
- Docs are served at `/api/v1/docs` and the live spec at `/api/v1/openapi.json`.

### Idempotency keys
- **Required** (`Idempotency-Key: <uuid>` header) on: `POST /orders`, `POST /payments`, `POST /orders/{id}/cancel`, `POST /refunds`. Optional on other `POST` requests.
- Scope: `(user_id, key)`. Stored in Postgres with a request-body hash and the final response. Kept for 24h.
  - Same key and same body: replay the stored response (same status and body).
  - Same key and different body: `422` with `idempotency_key_mismatch`.
  - Same key while the first request is still in flight: `409` with `idempotency_in_progress`.
- Clients generate the key once per user intent and reuse it on retries. Never generate a new key for each retry.

### Error format (every non-2xx response)
```json
{
  "error": {
    "code": "insufficient_stock",
    "message": "Only 2 units of SKU TSHIRT-RED-L are available.",
    "details": [
      { "field": "items[0].quantity", "issue": "exceeds_available", "meta": { "available": 2 } }
    ],
    "request_id": "01JF..."
  }
}
```
- `code` is a stable `snake_case` machine string that clients branch on. `message` is human-readable and may change.
- Status mapping: `400` malformed, `401` unauthenticated, `403` forbidden, `404` not found, `409` conflict/state, `422` validation, `429` rate limited, `500` internal (no stack traces or internals leaked).
- Validation errors (`422`) list every invalid field in `details`.

### OpenAPI alignment
- The FastAPI-generated spec is the contract. It is snapshotted to `backend/openapi.json` and committed.
- Any change to a route, schema or error code regenerates the snapshot **in the same change**. CI fails if the snapshot is stale.
- Web (`openapi-typescript`) and mobile (`openapi-generator` → `dart-dio`) clients are **generated** from the snapshot. Never hand-edit generated clients.
- Every endpoint declares its response models **and** its error responses (with `code` values) in the spec.
- Within `/v1`, changes are additive only: new optional fields and new endpoints. Removing or renaming a field, or making it required, is breaking.

---

## 5. Development rules

1. **Small, surgical edits.** Change only what the task requires. No drive-by refactors, renames, reformatting or dependency bumps.
2. **No unrequested rewrites.** Don't restructure files, swap libraries or "modernize" code unless asked. Propose it and wait.
3. **Strict validation everywhere.**
   - Pydantic models use `model_config = ConfigDict(strict=True, extra="forbid")`.
   - Constrain every field (lengths, ranges, enums, formats).
   - Never trust client-sent prices, totals, roles or statuses.
   - Mirror critical invariants with DB constraints.
4. **Layering:** routers contain no business logic. Services contain no HTTP objects. Models are never returned directly; always map them to response schemas.
5. **Transactions:** stock, order and payment changes happen in one DB transaction with row locks. No external HTTP calls while a row lock is held.
6. **Migrations:** Alembic only, append-only. Never edit a migration that has been merged. Every migration must have a working downgrade.
7. **Tests:** every behavior change gets a test (pytest for the backend, `flutter test` for mobile). Bug fixes start with a failing test.
8. **Contracts:** API changes update `backend/openapi.json` and, if they touch rules here, this document, in the same change.
9. **Secrets:** keep them in `.env` only (git-ignored) and document them in `.env.example`. Never log tokens, passwords, card data or full webhook secrets.
10. **No PHP**, in the project or in its tooling.
11. **Decisions:** record notable architecture choices as an ADR in `docs/adr/`.

---

## 6. SOT maintenance rule (strict)

1. **Same-task updates.** A task that changes any of the following must update this document **in the same task or commit**:
   - an architectural decision or stack component
   - a database entity, column, constraint or enum value
   - an API endpoint, request/response schema, error `code` or header rule
   - the auth flow or payment flow
   - a folder or naming convention
2. **Log it.** Each such change also adds a short dated entry (`YYYY-MM-DD`, newest first) to **§7 Progress & Decisions Log**: what changed and why, in 1–2 lines.
3. **Conflicts stop work.** If a requested change conflicts with this document, **stop and ask for confirmation** before modifying either this document or any code. Do not silently pick one side.
4. **Money naming.** Never introduce an amount field that is not in minor units or that lacks a currency. If a new currency or a change to the default currency is needed, confirm it with the owner first.

---

## 7. Progress & Decisions Log

- **2026-12-09**: Backend skeleton added:
  - FastAPI with `GET /api/v1/health` (PostgreSQL + Redis checks) and the global error envelope and `X-Request-ID` middleware.
  - Strict `StrictModel` base for schemas.
  - `backend/openapi.json` snapshot, plus `scripts/export_openapi.py --check`, enforced by a pytest test.
- **2026-12-09**: Layout change at the owner's request: settings live in `backend/app/config.py` (not `app/core/`). `app/api/deps.py` holds shared dependencies. Alembic is a dependency, but it will be initialised alongside the first models.
- **2026-12-09**: **Confirmed** `INR` as the default currency at launch, stored as integer paise. The provisional status is removed.
- **2026-12-09**: **Confirmed** `docker-compose.yml` is local-only: ports bind to `127.0.0.1`, `.env` is git-ignored, and only `.env.example` is committed.
- **2026-12-09**: Base scaffold: `backend/`, `web/`, `mobile/` folders created (empty). `docker-compose.yml` runs PostgreSQL 16 and Redis 7 with healthchecks, bound to localhost. `.env.example` added.
- **2026-12-09**: Money clarified: all `*_amount` fields are integer minor units (paise for INR). Default currency is `INR`, **provisional, awaiting confirmation**.
- **2026-12-09**: Added the strict SOT maintenance rule (§6) and this log.
- **2026-12-09**: Git initialised with remote `origin` = `github.com/pankajraju123/organic-hulk` (SHA-256 object format, to match the remote). Branch `main`.
- **2026-12-09**: Stack chosen: FastAPI, PostgreSQL 16, Redis 7, Next.js, Flutter + Riverpod, Docker Compose. No PHP.
