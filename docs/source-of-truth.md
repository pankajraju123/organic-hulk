# Source of Truth

This is the authoritative reference for the product-selling platform. If code and this document disagree, the code is wrong or this document must be updated in the same change. **Do not change a contract silently.**

---

## 1. Stack

| Layer | Choice | Notes |
|---|---|---|
| Host OS | Ubuntu 24.04 LTS | Docker Engine + Compose plugin |
| Backend API | **FastAPI** (Python 3.12) | Pydantic v2 (strict), async SQLAlchemy 2.x, Alembic |
| Background jobs | In-process sweeper now; arq (Redis-backed) later | The unpaid-order expiry sweep runs inside the API process (`app/workers/expiry.py`, `SKIP LOCKED`, safe with several replicas). Webhooks are processed inline (fast, DB-only). arq comes in when a job needs a queue (e.g. emails). |
| Design system | Shared tokens in [`docs/design-system.md`](design-system.md) (**v2 "Earth & Botanical"**, 2026-12-10) | Alabaster canvas, stone surfaces, evergreen primary, terracotta accent (tags, low stock, bulk only); Fraunces + Inter (+ Noto Sans Devanagari); light theme only for now. Colour, status states, type, spacing, radius and elevation for Next.js and Flutter. WCAG AA contrast is verified. Token changes are SOT changes. |
| Payments | **Razorpay** + **Cash on Delivery** | India only. Razorpay covers UPI, cards, netbanking and wallets, with amounts in paise. Uses Razorpay Orders API, Checkout (`razorpay_flutter` and web `checkout.js`) and webhooks. **Local development and tests use a built-in simulated provider** (no Razorpay account, keys or KYC) behind the same payment-provider interface; see §3 "payments". |
| Database | **PostgreSQL 16** | Single source of truth for all state |
| Cache / queues | **Redis 7** | Rate limits, job queue, short-lived caches. Never the only copy of business data. |
| Web frontend | **Next.js 16** (App Router, TypeScript, Tailwind CSS 4), backend-for-frontend | Types generated from `backend/openapi.json` (`openapi-typescript`, `npm run gen:api`). Cache Components on. See §4 "Web app". |
| Mobile | **Flutter 3.50** (Android now; iOS builds need a Mac), **Riverpod 3**, go_router, `material_ui` | Dio client generated from OpenAPI (`mobile/packages/storefront_api`). App id `com.ourstore.storefront`. See `mobile/README.md` for running on a phone. |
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
│   ├── design-system.md         # shared design tokens (web + Flutter)
│   └── adr/                     # architecture decision records (NNNN-title.md)
├── backend/
│   ├── pyproject.toml
│   ├── Dockerfile
│   ├── alembic.ini
│   ├── alembic/                 # async env.py + versions/ (append-only)
│   ├── openapi.json             # committed spec snapshot, regenerated on API change
│   ├── scripts/export_openapi.py  # write / --check openapi.json
│   ├── app/
│   │   ├── main.py              # app factory, lifespan (engine + redis), routers
│   │   ├── config.py            # pydantic-settings, env vars + repo-root .env
│   │   ├── core/                # errors, request id, security, idempotency, logging
│   │   ├── db/                  # session, base model
│   │   ├── db/                  # Base, naming convention, mixins, uuid7
│   │   ├── models/              # SQLAlchemy models (+ enums.py)
│   │   ├── schemas/             # Pydantic request/response models
│   │   ├── services/            # business logic (no HTTP concerns)
│   │   ├── api/deps.py          # shared dependencies (engine, redis)
│   │   ├── api/v1/              # routers only: parse → call service → serialize
│   │   └── workers/             # background loops (order expiry sweep)
│   └── tests/
├── web/                         # Next.js storefront (BFF); see §4 "Web app"
│   ├── package.json             # dev, build, lint, typecheck, gen:api
│   ├── .env.example             # API_BASE_URL (server-side only)
│   └── src/
│       ├── app/                 # pages + api/ route handlers (auth, /api/v1 proxy)
│       ├── components/          # client UI (cart, checkout, orders, …)
│       └── lib/                 # api/schema.d.ts (generated), client/, server/, money
└── mobile/                      # Flutter app; see mobile/README.md
    ├── pubspec.yaml
    ├── tool/gen_api.sh          # regenerate the API client (OpenAPI Generator + build_runner)
    ├── packages/storefront_api/ # GENERATED Dio client (lib/ never hand-edited; pubspec maintained)
    ├── lib/
    │   ├── main.dart, router.dart
    │   ├── core/                # config, api (Dio + auth interceptor), auth, theme tokens, money
    │   └── features/<feature>/  # catalog, cart, checkout, orders, addresses, auth, account
    └── test/
```

---

## 3. Core entities

Implemented as SQLAlchemy 2.0 models in `backend/app/models/`, created by Alembic migration `0001`.

Conventions for all tables:
- `id` is a **UUID**: v7, generated in the app (`app/db/ids.py`). `gen_random_uuid()` is the DB-side fallback for raw SQL inserts. Never expose sequential integer IDs.
- Every table has `created_at` and `updated_at` (`timestamptz`, UTC).
- **Money** is stored as a `bigint` amount in **minor currency units** plus a `currency` (ISO 4217, `varchar(3)`, `CHECK ~ '^[A-Z]{3}$'`, default `'INR'`). Never use floats or decimals of major units.
  - Every column or field ending in `_amount` holds **minor units**: paise for INR (₹1 = 100 paise), cents for USD. `price_amount = 49900` with `currency = "INR"` means ₹499.00.
  - Conversion to major units happens **only** for display in web and mobile, never in the API or the DB.
  - **Default currency: `INR`** (**confirmed 2026-12-09**). Single-currency at launch, but `currency` is always stored and returned.
- Status and role columns are `varchar` with a named `CHECK (... IN (...))`, not native PG enums, so adding a value is a simple migration. Allowed values live in `app/models/enums.py`.
- Constraint names are deterministic (`pk_`, `fk_`, `uq_`, `ck_`, `ix_` + table + columns; see `NAMING_CONVENTION`).
- Enforce invariants in the DB (FKs, `CHECK`, `UNIQUE`), not only in code.
- Soft-delete (`deleted_at`) applies only to `products` and `product_variants`. Everything else is never deleted or is hard-deleted by policy.
- ORM relationships use `lazy="raise"`: load related rows explicitly (`selectinload`). Implicit lazy loads are an error under async.

### GST: India, single seller, Meesho-style (confirmed 2026-12-09)
**Business model: single seller** with one GSTIN (not a marketplace: no sellers table and no TCS). Like Meesho, customers see **one GST-inclusive price**, and the tax is worked out of it.

- **All prices include GST.** `price_amount` and `unit_price_amount` are what the customer pays per unit. Rates are in basis points (`1800` = 18%).
- **Rate per product:** `products.gst_rate_bps` plus an optional `hsn_code`.
  - Optional **price slab** (`gst_slab_threshold_amount` + `gst_rate_above_slab_bps`), as used for apparel and footwear.
  - Example: 5% when a piece's taxable value is ≤ ₹2,500, else 18%. Set `gst_rate_bps = 500`, `gst_slab_threshold_amount = 250000`, `gst_rate_above_slab_bps = 1800`.
  - The slab compares the **taxable value at the base rate** (`unit_price / (1 + base rate)`) with the threshold. Rates are data, not code: verify them with your CA.
- **Line tax** = `round_half_up(line_total × rate / (10000 + rate))` paise, using the effective (post-slab) rate. The rate, HSN and tax are **snapshotted** on the order item.
- **Place of supply** = the delivery address state (2-digit GST state code, e.g. `29` Karnataka, `27` Maharashtra). The seller state comes from the `SELLER_STATE_CODE` setting and is snapshotted on the order. **Seller state: `02` Himachal Pradesh** (owner, 2026-12-09, "for now"; re-confirm against the GSTIN before launch). Delivery within Himachal gets CGST + SGST; delivery to any other state gets IGST. If the setting is missing, checkout must refuse to place orders.
  - **Intra-state** (same state): CGST + SGST, half each. The odd paisa goes to SGST.
  - **Inter-state**: IGST only.
  - The DB enforces this with `CHECK`s, on lines and on the order.
- **Delivery charge (confirmed 2026-12-09):**
  - **Free** when the GST-inclusive subtotal is **≥ `FREE_DELIVERY_THRESHOLD_AMOUNT`**. Otherwise a flat `DELIVERY_CHARGE_AMOUNT` applies.
  - Both are settings in paise: **₹499 free-delivery threshold and ₹49 fee, confirmed 2026-12-09** (`49900` / `4900`).
  - The fee is GST-inclusive. Delivery is part of a composite supply, so it is taxed at the **principal line's rate**: the highest `line_total_amount`, with ties going to the higher rate.
  - It is stored as `shipping_gst_rate_bps` and `shipping_tax_amount` and split the same way as the lines.
- **Order totals:** `total = subtotal + shipping` (tax is never added on top).
  - `tax_amount` = Σ line tax + shipping tax.
  - `cgst_amount + sgst_amount + igst_amount = tax_amount`.
- Executable rules live in `backend/app/services/gst.py` (pure functions, unit-tested).
- *Later (invoice task):* the GST tax-invoice number series (≤ 16 chars, unique per financial year) and the invoice PDF.

### users
**Identity is a verified email** (email OTP sign-in, confirmed 2026-12-09). Phone becomes a second identity once SMS OTP is added. There are no passwords. `CHECK (email IS NOT NULL OR phone IS NOT NULL)`.
| Field | Type | Rules |
|---|---|---|
| email | varchar(320) null | unique. Trimmed and stored **lowercased** (the app normalises it; `CHECK (email = lower(email))` enforces it). Set by email OTP sign-in. |
| email_verified_at | timestamptz null | set on first successful email OTP |
| phone | varchar(13) null | unique, E.164 `+91[6-9]XXXXXXXXX` (CHECK). For SMS OTP later. |
| phone_verified_at | timestamptz null | set on first successful SMS OTP (later) |
| full_name | varchar(200) null | collected after first sign-in (`is_new_user`) |
| role | `customer`, `admin` | default `customer` (CHECK, since migration `0001`) |
| is_active | bool | default true |

**Roles (confirmed 2026-12-10).** `customer` shops; `admin` can also use `/api/v1/admin/*` and the web `/admin` panel. Rules live in `app/services/roles.py` and run inside the sign-in transaction:
1. **Configured admins:** a user whose email is in `ADMIN_EMAILS` (JSON list, lowercased) becomes `admin` at sign-in, whether the account is new or existing.
2. **Bootstrap (first user):** when no active admin exists, the user **being created** becomes `admin`.
   - A transaction-scoped advisory lock (`pg_advisory_xact_lock`) makes simultaneous first sign-ups take turns, so only one wins.
   - Existing accounts are never promoted by this rule.
   - Controlled by `ADMIN_BOOTSTRAP_FIRST_USER`: unset means **on in `local`/`test` and off in `staging`/`production`**. On a live store, a stranger signing up while no admin exists must not become admin, so admins there come from `ADMIN_EMAILS` or the CLI.
3. Everyone else is `customer`.
- **CLI:** `python -m app.admin list | grant <email> | revoke <email>`. The account must already exist, and the **last active admin cannot be revoked**.
- `GET /me` and the sign-in response include `role`, so clients can show admin entry points; the API is the authority.

### products
| Field | Type | Rules |
|---|---|---|
| slug | varchar(200) | unique, URL-safe |
| title | varchar(300) | required |
| description | text null | |
| status | `draft`, `active`, `archived` | default `draft`; only `active` is visible to customers |
| hsn_code | varchar(8) null | `^[0-9]{4,8}$` |
| gst_rate_bps | int | required, `0..10000`; the base rate |
| gst_slab_threshold_amount | bigint null | paise per unit (taxable value); `> 0` |
| gst_rate_above_slab_bps | int null | `0..10000`; set **together** with the threshold, or neither |
| deleted_at | timestamptz null | |
| category_id | FK → categories (RESTRICT) null | indexed; a product without a category is still sold |
| short_note | varchar(160) null | one line under the title on cards ("Aged 2 years · ideal for biryani") |
| unit_label | varchar(20) | default `pack`, not blank; price suffix ("₹189 / bag") |
| badges | varchar(20)[] | default `{}`; CHECK subset of `organic`, `best_seller`, `bulk_save`, `new_arrival` (`ProductBadge`) |
| tags | varchar(40)[] | default `{}`, at most 12 (CHECK); short highlights ("Unpolished") |
| specs | jsonb | default `[]`, CHECK it is an array; rows `{"label", "value"}` for the spec table |
| featured_rank | int | default 0, `>= 0`; higher shows first in `sort=featured` |

Merchandising fields (migration `0008`) have no write API yet: they are set by the seed or by SQL until an admin exists.

### categories
Single-level storefront categories (migration `0008`).
| Field | Type | Rules |
|---|---|---|
| slug | varchar(80) | unique, `^[a-z0-9]+(-[a-z0-9]+)*$` (CHECK) |
| name | varchar(80) | not blank |
| description | varchar(300) null | |
| position | int | display order, `>= 0` |
| is_active | bool | inactive categories are hidden and filter to nothing |

### product_images
| Field | Type | Rules |
|---|---|---|
| product_id | FK → products (CASCADE) | unique with `position` |
| url | varchar(500) | CHECK `^(https://\|/media/)`. `/media/…` files live in `backend/media/` and are served by the API at `/media` (StaticFiles). Responses return absolute URLs. |
| alt | varchar(200) | required (accessibility) |
| width, height | int `> 0` | intrinsic pixels, so clients reserve space (no layout shift) |
| position | int `>= 0` | display order; the first image is the card image |

### product_variants
The **sellable unit**. Carts, inventory and orders always reference a variant, never a product.
| Field | Type | Rules |
|---|---|---|
| product_id | FK → products (RESTRICT) | indexed |
| sku | varchar(64) | unique |
| name | varchar(200) | e.g. "Red / L" |
| options | jsonb | default `{}`, e.g. `{"color":"red","size":"L"}` |
| price_amount | bigint | `>= 0`, paise, **GST-inclusive** |
| currency | varchar(3) | default `INR` |
| is_active | bool | default true |
| deleted_at | timestamptz null | |

### inventory
One row per variant (single warehouse for now).
| Field | Type | Rules |
|---|---|---|
| variant_id | FK → product_variants (RESTRICT) | unique |
| on_hand | int | `>= 0`, default 0 |
| reserved | int | `>= 0`, `reserved <= on_hand`, default 0 |

- `available = on_hand - reserved` (computed, never stored).
- All changes use `SELECT ... FOR UPDATE` on the row inside a transaction.
- **Online (Razorpay):** stock is **reserved** when the order is placed (`pending_payment`). It is **committed** (`on_hand -= qty`, `reserved -= qty`) when payment succeeds, and **released** on cancel, payment failure or expiry.
- **COD:** stock is **committed at placement** (`confirmed`) and returned (`on_hand += qty`) if the order is cancelled or comes back undelivered.

### carts / cart_items
**Sign-in required (confirmed 2026-12-09):** only signed-in users have carts, so there are **no guest carts and no merging** for now. The `cart_token` column and the owner CHECK stay in place for a possible future guest cart, but no API uses them.

| carts | Rules |
|---|---|
| user_id | FK → users. Nullable in the schema (reserved for guest carts); always set by the API today. |
| cart_token | varchar(64), unique, nullable. Reserved for guest carts; unused. |
| (owner) | `CHECK (user_id IS NOT NULL OR cart_token IS NOT NULL)` |
| status | `active`, `converted`, `abandoned`; default `active` |
| currency | default `INR` |
| | **at most one `active` cart per user** (partial unique index `uq_carts_active_user_id`). Created lazily on the first item. |

| cart_items | Rules |
|---|---|
| cart_id (CASCADE), variant_id (RESTRICT) | unique together |
| quantity | `1..MAX_QUANTITY_PER_ITEM` (setting, default **10**, allowed 1–10). DB CHECK `quantity BETWEEN 1 AND 10` is the backstop. |
| added_price_amount | bigint `>= 0`: the unit price when the line was **first added**. Used **only** for the `price_changed` flag; changing the quantity keeps it. |

- Carts do **not** reserve stock. **Prices are always live** from the variant (confirmed 2026-12-09) and never trusted from the client.
- The quantity limit applies per item **per order**; checkout must enforce it again.

### orders / order_items
**Order numbers (confirmed 2026-12-09):** `ORD-YYYY-NNNNNN`. The DB default comes from `next_order_number()` (migration `0001`):
- `YYYY` is the current year in **India time (Asia/Kolkata)**.
- `NNNNNN` comes from **one continuous sequence** (`order_number_seq`) that is **never reset** per year. It is zero-padded to at least 6 digits and grows past 999999 without truncating.
- Numbers may have gaps (rolled-back transactions). Never rely on them being contiguous.

| orders | Rules |
|---|---|
| number | varchar(32), unique, DB-generated (see above) |
| user_id | FK → users (RESTRICT), **required** (sign-in needed to order), indexed |
| status | see state machine below; default `pending_payment` (online), set to `confirmed` for COD |
| payment_method | `online` (Razorpay) or `cod`; required |
| subtotal_amount | bigint, sum of GST-inclusive `line_total_amount` |
| shipping_amount | bigint, default 0; the delivery charge (GST-inclusive), 0 at or above the free-delivery threshold |
| tax_amount | bigint, **all** GST included in the total (lines + shipping), `<= subtotal + shipping` |
| shipping_tax_amount, shipping_gst_rate_bps | GST inside `shipping_amount`, at the principal line's rate |
| cgst_amount, sgst_amount, igst_amount | sum = `tax_amount`. Intra-state means IGST = 0; inter-state means CGST = SGST = 0. |
| seller_state_code, place_of_supply_state_code | 2-digit GST state codes. Seller state is snapshotted from settings; place of supply is the delivery state. |
| total_amount | bigint, `= subtotal_amount + shipping_amount` (CHECK) |
| (all amounts) | `>= 0`, paise |
| currency | default `INR` |
| shipping_address | jsonb snapshot, required |
| billing_address | jsonb snapshot, nullable |
| idempotency_key | varchar(255), unique per `(user_id, idempotency_key)` |
| reservation_expires_at | timestamptz null | online: end of the payment window (stock hold). Partial index `ix_orders_pending_payment_expiry` (where `status = 'pending_payment'`) serves the expiry sweep. |
| cancellation_reason | `customer`, `payment_failed`, `payment_expired`, `seller` (admin cancel), `delivery_failed` (COD returned undelivered; migration `0009`), null | set together with `cancelled_at` (CHECK); a `cancelled` order always has both (CHECK) |
| cancelled_at | timestamptz null | |

| order_items | Rules |
|---|---|
| order_id (CASCADE), variant_id (RESTRICT) | both indexed |
| sku, title, unit_price_amount, hsn_code, gst_rate_bps | **snapshotted** at order time and immutable. `title` = product title + variant name. `gst_rate_bps` is the effective rate after any slab. |
| quantity | `> 0` |
| line_total_amount | `= unit_price_amount * quantity` (CHECK) |
| tax_amount | GST included in the line, `0..line_total_amount` |
| cgst_amount, sgst_amount, igst_amount | sum = `tax_amount` |

**Order state machine** (transitions only through the service layer):
```
Online (simulated / Razorpay):
pending_payment → paid → fulfilled → (refunded | partially_refunded)
pending_payment → cancelled            (customer cancel / payment failed / payment window expired)
cancelled       → paid                 (late capture after payment_failed / payment_expired, only if
                                        every line's stock is still available; otherwise the order
                                        stays cancelled and the payment is a refund due)
paid            → fulfilled            (admin "fulfill" = delivered)
paid            → cancelled → refunded (not built yet: paid orders can't be cancelled via the API)

Cash on Delivery:
confirmed → fulfilled                  (admin "fulfill": delivered; the COD payment is marked succeeded = cash collected)
confirmed → cancelled                  (customer or admin cancel before dispatch [customer | seller], or admin
                                        "delivery_failed": returned undelivered; stock restocked, COD payment failed)
```
Admin actions (`POST /admin/orders/{id}/actions`) only take these arrows: `fulfill` from `paid`/`confirmed`, `cancel` from `pending_payment`/`confirmed`, and `delivery_failed` from COD `confirmed`. Anything else returns `409 order_action_not_allowed`.

### payments
| Field | Type | Rules |
|---|---|---|
| order_id | FK → orders (RESTRICT), indexed | an order can have multiple attempts |
| provider | `razorpay`, `cod` or `simulated` | `simulated` = local/test gateway (migration `0007`) |
| provider_order_id | varchar(255) null | Razorpay `order_…`, unique per provider. Created server-side before Checkout opens. |
| provider_payment_id | varchar(255) null | Razorpay `pay_…`, unique per provider; null until the customer pays |
| status | `requires_action`, `processing`, `succeeded`, `failed`, `refunded`, `partially_refunded` | default `processing`. Online attempts start `requires_action` (waiting for the customer). **At most one open (`requires_action`/`processing`) attempt per order** (partial unique index `uq_payments_open_order_id`). |
| amount | bigint `> 0` | paise; must equal the order total at creation |
| currency | | default `INR` |
| raw_last_event | jsonb null | |

- The **webhook is authoritative** for payment status. A client-side "success" callback never marks an order paid.
- **Razorpay flow:**
  1. The server creates a Razorpay Order with the `amount` in paise, `currency` INR and our order `number` as the `receipt`.
  2. The app opens Checkout with that `order_id`.
  3. The client sends back `razorpay_order_id`, `razorpay_payment_id` and `razorpay_signature`. The server verifies the HMAC-SHA256 of `order_id|payment_id` with the key secret. This is only for showing a quick "processing" state.
  4. The `payment.captured` / `order.paid` webhook marks the payment `succeeded` and the order `paid`. Payments are auto-captured.
- **COD:**
  - A `payments` row with `provider = cod` and `status = processing` is created at placement.
  - It is marked `succeeded` when the courier remits the cash, or `failed` if the order comes back undelivered.
  - COD fee: none.
- Secrets `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET` and `RAZORPAY_WEBHOOK_SECRET` live only in `.env`. Only the key ID is ever sent to clients.

**Payment provider setting (confirmed 2026-12-09):** `PAYMENT_PROVIDER` = `simulated` (default) or `razorpay`.
- **`simulated`** is a built-in fake gateway for local development and tests, chosen because the project is a learning project for now and Razorpay test keys need full KYC. It needs no account, keys or network.
  - It mirrors the Razorpay flow: create a provider order, a small simulated checkout page served by the backend (pay / fail / cancel), and a webhook signed with HMAC-SHA256 over the raw body. The webhook is verified and deduplicated by the **same** code path as Razorpay's.
  - Settings **refuse** it in `staging` and `production`.
- **`razorpay`** is the real gateway. Settings require all three `RAZORPAY_*` secrets. Switching later is a `.env` change, not a code change.
- Both implement the `PaymentProvider` interface in `app/services/payment_providers.py`: `create_order(amount, currency, receipt)` and `parse_webhook(raw_body, headers)` (verify + parse, or `400`). Implementations never touch the DB.
  - The simulated provider speaks **Razorpay's webhook wire format**: `X-Razorpay-Signature` (HMAC-SHA256 hex of the raw body), `X-Razorpay-Event-Id`, and the same event JSON. Its secret is derived from `JWT_SECRET`, so no extra setting is needed. Its order ids are `order_sim` + 32 hex characters (unguessable; they also address its checkout page).
  - `RazorpayProvider.create_order` calls the Razorpay Orders API over HTTPS (stdlib, 10 s timeout, `502` `payment_provider_error` on failure). *It is not yet exercised against live Razorpay*; its webhook parser is shared and tested.
  - *Not built yet:* the optional client-side Razorpay signature check (step 3 of the flow above). It only matters for a quicker "processing" screen.
- **Settlement rules (webhook):**
  - **Success** (`payment.captured` / `order.paid`): the event amount and currency must equal the attempt's, otherwise the event is stored as `failed` and nothing changes. The payment becomes `succeeded`.
    - `pending_payment` → `paid`: the held stock is committed (`on_hand -= qty`, `reserved -= qty`).
    - Order cancelled for `payment_failed`/`payment_expired` → revived to `paid` if stock is still available (`on_hand -= qty`); otherwise it stays cancelled with `refund_due`.
    - Customer-cancelled order → stays cancelled with `refund_due`. Refunds are handled manually for now.
  - **Failure** (`payment.failed`, including the simulated "cancel"): only an open attempt changes. It becomes `failed`, and a `pending_payment` order is cancelled (`payment_failed`) with its hold released (`reserved -= qty`).
  - Already-settled attempts ignore further events, so replays are harmless.
- **Lock order** everywhere: order row, then payment row, then inventory rows in `variant_id` order. The gateway call in `POST /orders/{id}/payments` happens with **no transaction open** (§5.5).

### webhook_events (inbound)
| Field | Type | Rules |
|---|---|---|
| provider | varchar(32) | |
| provider_event_id | varchar(255) | **unique (provider, provider_event_id)** for dedupe |
| event_type | varchar(100) | |
| payload | jsonb | raw body, stored before processing |
| signature_verified | bool | unverified events are rejected (400), never processed |
| status | `received`, `processed`, `failed`, `ignored` | default `received` |
| attempts | int | `>= 0`, default 0 |
| processed_at | timestamptz null | |
| last_error | text null | |

Flow (`POST /api/v1/webhooks/{provider}`, one transaction): verify the signature (invalid: `400`, nothing stored), insert the row (a duplicate `(provider, provider_event_id)` returns `200 {"status":"duplicate"}` and does nothing), apply the event, set `status` (`processed` / `ignored` / `failed`, with `last_error` as a note), commit, and return `200`. Processing is DB-only and fast, so it runs inline rather than in a queue. If it errors, everything rolls back and the gateway's retry starts clean. The Razorpay signature covers the body but not the event-id header, so a replayed body under a new id is stored but changes nothing, because settled attempts ignore events.

**Razorpay specifics:** the signature is `X-Razorpay-Signature`, an HMAC-SHA256 of the **raw** request body with the webhook secret. `provider_event_id` comes from the `X-Razorpay-Event-Id` header, which is the dedupe key.

### addresses
Saved delivery addresses (address book). Orders **snapshot** the chosen address into `orders.shipping_address`, so addresses can be hard-deleted.
| Field | Type | Rules |
|---|---|---|
| user_id | FK → users (CASCADE) | indexed |
| full_name | varchar(100) | recipient name; trimmed, inner spaces collapsed, not blank (CHECK) |
| phone | varchar(13) | courier contact, +91 E.164 (CHECK); the API normalises Indian formats |
| line1 | varchar(200) | house / flat / building; not blank |
| line2 | varchar(200) null | street / area / locality |
| landmark | varchar(120) null | |
| city | varchar(100) | not blank |
| state_code | varchar(2) | **GST state code = place of supply**. CHECK limits it to the 36 current states/UTs (`app/core/india.py`). Excluded: 25 (merged into 26), 28 (old AP; use 37), 97 and 99. |
| pincode | varchar(6) | `^[1-9][0-9]{5}$` (CHECK) |
| is_default | bool | **at most one per user** (partial unique index `uq_addresses_default_user_id`) |

- The first address is always the default. Deleting the default promotes the most recently updated remaining address.
- At most **20** addresses per user.
- Mutations lock the user's row first, so concurrent default switches serialise.
- *Not validated (yet):* pincode ↔ state consistency and serviceability. That needs a courier or pincode dataset; see "Checkout defaults".

### idempotency_keys
Storage for the `Idempotency-Key` rules in §4.
| Field | Type | Rules |
|---|---|---|
| user_id | FK → users (CASCADE) | unique together with `key` |
| key | varchar(255) | client-supplied |
| request_method, request_path | varchar | what the key was first used for |
| request_hash | varchar(64) | sha256 hex of the request body |
| status | `in_progress`, `completed` | default `in_progress` |
| response_status, response_body | int null, jsonb null | the stored response for replays |
| expires_at | timestamptz | indexed; created + 24h |

### otp_challenges
One code sent over one channel. **Only an HMAC of the code is stored**, keyed by `JWT_SECRET` and bound to channel + destination.
| Field | Type | Rules |
|---|---|---|
| channel | `email` (live), `sms` (reserved) | CHECK |
| destination | varchar(320) | normalised address. CHECK per channel: a lowercased email for `email`, `+91…` for `sms`. Index `(channel, destination, created_at)` for rate limits. |
| code_hash | varchar(64) | HMAC-SHA256 hex |
| expires_at | timestamptz | created + `OTP_TTL_SECONDS` (default **10 min**) |
| attempts | int | wrong guesses so far, `>= 0` |
| consumed_at | timestamptz null | set on success; a code is single-use |

### refresh_tokens
| Field | Type | Rules |
|---|---|---|
| user_id | FK → users (CASCADE) | indexed |
| family_id | uuid | indexed; one per sign-in, shared by all its rotations |
| token_hash | varchar(64) | unique, sha256 hex of the opaque token (the token itself is never stored) |
| expires_at | timestamptz | created + `REFRESH_TOKEN_TTL_DAYS` (default 30) |
| revoked_at | timestamptz null | set on rotation, logout, or reuse detection |
| replaced_by_id | FK → refresh_tokens (SET NULL) null | the token that replaced this one |

---

## 4. API contract rules

### General
- REST over HTTPS with JSON bodies. Base path `/api/v1`. Breaking changes require `/api/v2`.
- JSON keys are `snake_case`. Timestamps are ISO 8601 UTC (`2026-12-09T13:00:00Z`).
- Money is serialized as `{"amount": 49900, "currency": "INR"}`, where `amount` is in minor units (paise). Never send major-unit numbers or formatted strings.
- Resource IDs are UUID strings.
- Lists use cursor pagination: `?limit=20&cursor=...`, and the response is `{"data": [...], "next_cursor": "..." | null}`. Max `limit` is 100.
- Single resources are returned as the object itself (no wrapper).
- Auth: `Authorization: Bearer <access_token>`. Access tokens are short-lived JWTs (15 min). Refresh tokens are opaque, rotated and revocable. Mobile stores them in secure storage; web uses httpOnly cookies via the web server. See "Auth: email OTP" below.
- Every response includes an `X-Request-ID` header. It is echoed if the client sent one that matches `[A-Za-z0-9._-]{1,128}`; otherwise the server generates one.
- `GET /api/v1/health`: no auth. Returns `200 {"status":"ok","checks":{"postgres":"ok","redis":"ok"}}`, or `503` `service_unavailable` with `details[].field` naming each unreachable dependency. Each check has a timeout of `HEALTH_CHECK_TIMEOUT_SECONDS` (default 2s).
- Docs are served at `/api/v1/docs` and the live spec at `/api/v1/openapi.json`.
- **CORS:** `CORS_ALLOW_ORIGINS` (a JSON list). If unset, `local`/`test` allow `http://localhost:3000` and `http://127.0.0.1:3000`, and staging/production allow none. Credentials are off (Bearer only); the allowed headers include `Idempotency-Key`, and `X-Request-ID`, `Idempotent-Replayed` and `Retry-After` are exposed. The web app calls the API server-side, so browsers rarely need CORS; this is for local tools on :3000.
- **Dev seed:** `cd backend && .venv/bin/python -m app.seed` is idempotent and matches by slug:
  - It inserts the 6 grocery categories and any of the 11 sample products that are missing (prices in paise, GST rates incl. an apparel slab, stock incl. low and out-of-stock, badges, tags, specs, featured ranks).
  - It fills the storefront fields of existing sample products that have no category yet. Nothing else is changed, and stock is never touched.
  - Refused outside `local`/`test`. The rates and HSN codes are sample data.
  - Images: a sample product with no image gets its **illustrated packshot** `media/products/sample-<slug>.svg` (800×1000, alt "Illustration of …", drawn by `scripts/make_sample_media.py`). These are illustrations, not photos.
- **Product photos (no admin panel yet):** `python -m app.media list|add|remove` (see `backend/README.md`).
  - `add` validates by **content** with Pillow: JPEG, PNG or WebP only, ≤ 10 MB, ≤ 8000 px, and decompression bombs refused. SVG uploads are refused because SVG can carry scripts; the only SVGs served are our own generated samples.
  - It copies the file to `media/products/<slug>-<random>.<ext>` and records its width and height. `--primary` makes it image 0 and shifts the others.
  - `remove` deletes the row and the file once nothing references it.
  - An admin panel (role `admin` already exists on users) is the planned replacement.

### Auth: email OTP (confirmed 2026-12-09; mobile OTP deferred)
Sign-up and sign-in are the same flow. No passwords. The response never reveals whether an email already has an account.
1. `POST /api/v1/auth/otp/email/request {email}` returns `202 {expires_in_seconds, resend_after_seconds}` and emails a 6-digit code.
   - The email is trimmed and lowercased. An invalid address returns `422` (`details[0].field = "email"`).
   - Limits per address: one send per `OTP_RESEND_COOLDOWN_SECONDS` (30 s) and at most `OTP_MAX_SENDS_PER_HOUR` (5). Beyond that: `429` `otp_rate_limited` with a `Retry-After` header and `details[0].meta.retry_after_seconds`.
   - If the mail provider fails: `503` `otp_delivery_failed`.
2. `POST /api/v1/auth/otp/email/verify {email, code}` returns `200 {token_type, access_token, expires_in, refresh_token, refresh_expires_in, user, is_new_user}`.
   - Only the **latest** unused code for that address counts; a new request supersedes older codes. Codes are single-use and expire after **10 min**.
   - Wrong code: `400` `otp_invalid` with `meta.attempts_remaining`. After `OTP_MAX_ATTEMPTS` (5): `429` `otp_attempts_exceeded`, even for the right code, until a new code is requested. Expired or never requested: `400` `otp_expired`.
   - The first success creates the user (`is_new_user: true`, so the app asks for a name) and sets `email_verified_at`. A disabled user gets `403` `account_disabled`.
3. `POST /api/v1/auth/refresh {refresh_token}` returns `200` with a new token pair, and the old refresh token is revoked (**rotation**).
   - Presenting an already-revoked token is treated as theft: the **whole family** (that sign-in) is revoked, with `401` `refresh_token_reused`.
   - Other failures: `401` `invalid_refresh_token` or `refresh_token_expired`.
4. `POST /api/v1/auth/logout {refresh_token}` returns `204` and revokes that sign-in's family. It is idempotent, and other devices stay signed in.
5. `GET /api/v1/me` (Bearer) returns `{id, email, phone, full_name, role}`. Errors: `401` `unauthenticated` or `token_expired` (with `WWW-Authenticate: Bearer`), and `403` `account_disabled`.

**Tokens:** the access token is an HS256 JWT (`JWT_SECRET` ≥ 32 chars) lasting 15 min, with claims `iss=product-selling-api`, `sub`=user id, `typ=access`, `iat`, `exp`. The refresh token is opaque and lasts 30 days; only its sha256 is stored. Refresh tokens can never be used as access tokens.

**Session storage per client:**
- **Mobile (Flutter):** keep both tokens in `flutter_secure_storage` (iOS Keychain, Android Keystore), never in SharedPreferences, logs or analytics. Send `Authorization: Bearer <access>`. On `401` `token_expired`, call `/auth/refresh` **once** (single-flight), store the new pair, and retry. On any other refresh `401`, sign out locally.
- **Web (Next.js, backend-for-frontend):** the browser never sees tokens. Next.js server routes call this API and keep the tokens in cookies:
  - Cookies (as built): access `ps_at` (`HttpOnly; SameSite=Lax; Path=/`) and refresh `ps_rt` (`HttpOnly; SameSite=Strict; Path=/api`, so only the BFF route handlers ever receive it, including the proxy that refreshes).
    - `Max-Age` is `expires_in − 30 s` (refresh before the API rejects it) / `refresh_expires_in`.
    - `Secure` is on for production builds and off for `next dev` over `http://localhost`. Override with `COOKIE_SECURE`.
  - Server-side requests to the API attach the bearer token.
  - **Refresh is single-flight** per refresh token, and the result is reused for 30 s. Refresh tokens rotate and reuse revokes the whole sign-in, so parallel requests must share one refresh. A failed refresh clears both cookies.
  - State-changing BFF routes require same-origin requests (`Origin` host must equal `Host`; otherwise `403` `forbidden`), plus `SameSite`.
  - The API itself sets no cookies and needs no CSRF handling.

**Delivery (structured for more channels):** `app/services/otp_delivery.py` defines `OtpSender`, and the auth service is generic over `OtpChannel`. Only the sender and the user column (`email` / `phone`) differ per channel.
- **Email (live):** `EMAIL_PROVIDER=console` writes the code to the server log with a masked address. It is for local and test only, and Settings refuses it in staging and production. `EMAIL_PROVIDER=smtp` works with any SMTP service (Gmail/Workspace app password, Zoho, Brevo, SES…). Settings: `EMAIL_FROM`, `SMTP_HOST`, `SMTP_PORT` (587), `SMTP_SECURITY` (`starttls` | `ssl` | `none`, where `none` is local only), `SMTP_USERNAME`, `SMTP_PASSWORD`, and `BRAND_NAME` (used in the subject and body).
- **SMS (deferred):** the `sms` channel, `SmsOtpRequest`/`SmsOtpVerify` schemas and `SMS_PROVIDER` (`disabled` by default) are in place, but **no SMS route is exposed**. Adding MSG91 means an `SmsSender` for MSG91 with a DLT entity ID and template, plus `/auth/otp/sms/request` and `/verify`. The personal Jio SIM gateway was rejected for production (TRAI/DLT rules and reliability).
- *Open before launch:* per-IP rate limiting for OTP requests (Redis), on top of the per-address limits.

### Cart (sign-in required)
All routes need `Authorization: Bearer`; without it they return `401` `unauthenticated`. Every route returns the **whole cart** (`CartOut`), so clients just re-render.
- `GET /api/v1/cart` returns the cart. An empty cart is returned without creating any row.
- `PUT /api/v1/cart/items/{variant_id} {quantity}` **sets** the quantity (not a delta) and adds the line if missing. Idempotent and safe to retry; "add to cart" sends `current + 1`.
  - `quantity` must be 1–10 by schema, otherwise `422` `validation_error`. Above `MAX_QUANTITY_PER_ITEM`: `422` `quantity_limit_exceeded` with `meta.max_quantity`.
  - The variant must be sellable (active, not deleted, product visible), otherwise `404` `variant_not_found`. Quantity above available stock: `409` `insufficient_stock` with `meta.available`.
  - To remove an item, use DELETE (quantity 0 is invalid).
- `DELETE /api/v1/cart/items/{variant_id}` removes the line. It is idempotent (removing an absent item returns `200`).
- **CartOut:**
  - `items[]`: `variant_id`, `product_id`, `product_slug`, `product_title`, `variant_name`, `sku`, `options` and `quantity`.
  - Each item also has live `unit_price`, `added_unit_price`, `price_changed`, `line_total`, `gst_included`, `available_quantity`, `max_quantity` = min(limit, available), and `status`.
  - `image`: the product's first image `{url, alt, width, height}` (absolute URL) or null, for thumbnails (added 2026-12-10).
  - Top level: `item_count`, `max_quantity_per_item`, `can_checkout` and `delivery` (`free` | `charged` | `none`).
  - `summary`: `subtotal`, `delivery_charge`, `total`, `gst_included`, `free_delivery_threshold` and `amount_to_free_delivery`.
- **Line `status`:**
  - `ok`
  - `insufficient_stock` (quantity > available)
  - `out_of_stock` (available = 0)
  - `unavailable` (variant or product hidden or deleted)
  - **Only `ok` lines count toward the summary.** `can_checkout` = at least one line and every line `ok`. Unavailable lines stay visible so the user can remove them.
- **Summary rules:**
  - Delivery: ₹49 below ₹499, otherwise free. It is 0 when there are no `ok` lines.
  - `gst_included` = line GST + delivery GST at the principal line's rate (§3 GST). Shown as one total; the CGST/SGST/IGST split happens at checkout once the address is known.

### Addresses (sign-in required, except `/states`)
- `GET /api/v1/addresses/states` (public) returns `{data: [{code, name}]}`: the 36 states/UTs accepted for delivery, sorted by code. Use it to populate the state picker.
- `GET /api/v1/addresses` returns `{data: [Address]}`, default first, then the most recently updated (max 20, not paginated).
- `POST /api/v1/addresses` returns `201 Address`.
  - Body: `full_name`, `phone`, `line1`, `line2?`, `landmark?`, `city`, `state_code`, `pincode`, `is_default?`.
  - The first address is always the default; `is_default: true` switches the default.
  - More than 20 addresses: `409` `address_limit_reached`.
- `GET /api/v1/addresses/{id}` returns `Address`.
- `PATCH /api/v1/addresses/{id}` is a partial update: send only the fields to change. `null` clears `line2`/`landmark` only.
  - `null` for a required field, or an empty body: `422`.
  - `is_default` is **not** accepted here (`422`).
- `POST /api/v1/addresses/{id}/default` returns `200 Address`. It is idempotent.
- `DELETE /api/v1/addresses/{id}` returns `204`. If it was the default, the latest other address takes over.
- **Address** = `{id, full_name, phone, line1, line2, landmark, city, state_code, state_name, pincode, is_default}`.
- Another user's id behaves exactly like a missing one: `404` `address_not_found`. A malformed id returns `422`.
- **Validation:**
  - Text is trimmed with inner whitespace collapsed; blank is rejected.
  - `phone` must be an Indian mobile, normalised to `+91…`.
  - `pincode` is 6 digits and can't start with 0.
  - `state_code` must be one of the 36 codes (an enum in OpenAPI).
  - Unknown fields: `422`.

### Checkout rules (PROVISIONAL values, owner-approved 2026-12-09; adjustable later)
These are settings, so changing a value needs only `.env`.
| Rule | Provisional value | Setting |
|---|---|---|
| COD maximum order value | **₹2,000** (`200000` paise). COD is refused above it; exactly ₹2,000 is allowed. | `COD_MAX_ORDER_AMOUNT` |
| Stock hold for unpaid online orders | **15 minutes** (allowed 5–60), stored as `orders.reservation_expires_at`. A sweep in the API process cancels overdue orders (`payment_expired`), releases the hold and fails the open attempt, every `ORDER_EXPIRY_SWEEP_SECONDS` (default 60; 0 = off; one-off run: `python -m app.workers.expiry`). Held stock can stay reserved for up to one sweep interval past expiry. | `PAYMENT_HOLD_MINUTES` |
| Delivery coverage | **Pan-India**: all 36 states/UTs in `/addresses/states`, no pincode restrictions | (a pincode/serviceability list can be added later) |

### Orders: placement (sign-in required; Checkout Step 1)
`POST /api/v1/orders` with the **required** `Idempotency-Key` header returns `201 Order`.
- **Body:** `{address_id, payment_method: "cod" | "online", expected_total: Money}`. `expected_total` is the cart `summary.total` the user confirmed.
- **Idempotency-Key:** 8–255 chars of `[A-Za-z0-9._:-]` (send a UUID). Missing or malformed returns `422` `validation_error` (`field = "Idempotency-Key"`).
- **One transaction:**
  1. Claim the key.
  2. Lock the active cart, then its inventory rows in `variant_id` order (no deadlocks).
  3. Re-price the cart from live data, using the same code as `GET /cart`.
  4. Validate it, write the order, its item snapshots and the stock change, and convert the cart (`status = converted`).
  5. Store the response on the key and commit.
- **Checks, in order:**
  - Seller GST state missing: `503` `checkout_unavailable`.
  - Address not the user's: `404` `address_not_found`.
  - No active cart or no lines: `409` `cart_empty`.
  - Any line not `ok`, or quantity above `MAX_QUANTITY_PER_ITEM`: `409` `cart_not_ready`. Each problem line is listed in `details[]` (`field = items[i]`, `issue` = `out_of_stock` | `insufficient_stock` | `unavailable` | `quantity_limit_exceeded`, `meta` = `{variant_id, quantity, available, max_quantity}`).
  - Live total ≠ `expected_total.amount`: `409` `price_changed`. `details[]` lists the lines whose price moved since they were added (`meta.previous_amount` / `amount`), and a final `expected_total` entry with both totals. The client re-fetches the cart, shows the new prices and retries with the new total. `expected_total.currency` ≠ INR returns `422`. The client total is only compared, never used.
  - COD with total above the cap: `422` `cod_limit_exceeded` (`meta.max_amount`, `meta.amount`).
- **Effects:**
  - **COD:** status `confirmed`. Stock is committed (`on_hand -= qty`). A `payments` row (`provider = cod`, `processing`, amount = total) is created.
  - **Online:** status `pending_payment`. Stock is held (`reserved += qty`) until `payment_expires_at` (now + `PAYMENT_HOLD_MINUTES`). No payment row yet: the client starts the payment with `POST /orders/{id}/payments`.
- **GST:** line tax is the GST inside each line at its effective rate. Delivery tax uses the principal line's rate. Each part is split separately: CGST + SGST (odd paisa to SGST) when the delivery state = `SELLER_STATE_CODE`, otherwise IGST. Order CGST/SGST/IGST are the sums of the parts.
- **Order** = `{id, number, status, payment_method, items[], subtotal, delivery_charge, total, gst, shipping_address, payment_expires_at, created_at, payment, cancellation_reason, cancelled_at, refund_due}`.
  - `items[]`: `variant_id, sku, title, hsn_code, unit_price, quantity, line_total, gst_rate_bps, gst{total,cgst,sgst,igst}`.
  - `gst`: `total, cgst, sgst, igst`, `supply_type` (`intra_state` | `inter_state`), `seller_state_code`, `place_of_supply_state_code`, `delivery_gst_rate_bps` and `delivery_gst`.
  - `shipping_address`: the address snapshot plus `state_name`.
  - `payment`: the latest attempt `{id, provider, status, amount}`, or null (an online order not yet started).
  - `refund_due`: the order is cancelled but its latest payment succeeded.

### Orders: payment, cancel, history (sign-in required)
- `POST /api/v1/orders/{id}/payments` (**Idempotency-Key** required) returns `200 PaymentSession`.
  - The order must be the user's (`404` `order_not_found`), `online` and `pending_payment` (`409` `order_not_payable`), and inside its window (`409` `payment_window_expired`).
  - Returns the open attempt if there is one. Otherwise it creates the gateway order (no transaction open) and a `payments` row (`requires_action`).
  - **PaymentSession** = `{payment_id, order_id, order_number, provider, provider_order_id, status, amount, expires_at, checkout_url, razorpay_key_id}`. `simulated`: open `checkout_url` in a browser or WebView. `razorpay`: open Checkout with `razorpay_key_id` + `provider_order_id`.
  - The order changes **only** through the webhook. Afterwards the client polls `GET /orders/{id}`.
- `POST /api/v1/orders/{id}/cancel` (**Idempotency-Key** required) returns `200 Order`.
  - `pending_payment`: the hold is released. `confirmed` (COD): the stock is put back (`on_hand += qty`) and the COD payment becomes `failed`. Open attempts become `failed`, and the reason is `customer`.
  - Already `cancelled`: returned unchanged (`200`). Any other status: `409` `order_not_cancellable` (`meta.status`); paid orders need refunds, which are not built yet.
- `GET /api/v1/orders?limit=20&cursor=…` returns `{data: [OrderSummary], next_cursor}`: the user's orders, newest first. Keyset on `(created_at, id)`, `limit` 1–100, bad cursor: `422` `invalid_cursor`.
  - **OrderSummary** = `{id, number, status, payment_method, total, item_count, first_item_title, payment_expires_at, created_at}`.
- `GET /api/v1/orders/{id}` returns `Order`. Another user's order: `404` `order_not_found`.
- **Webhooks:** `POST /api/v1/webhooks/{provider}` (`razorpay` | `simulated`, no auth; the signature is the auth). Only the configured `PAYMENT_PROVIDER` is accepted, otherwise `404`. Returns `200 {"status": "processed" | "ignored" | "duplicate"}`. Errors: `400` `invalid_signature` / `invalid_webhook`. See §3 "webhook_events".
- **Simulated checkout (local/test only; `404` unless `PAYMENT_PROVIDER=simulated`):**
  - `GET /api/v1/payments/simulated/{provider_order_id}` serves an HTML page with the order number, amount, status and three buttons (design-system tokens).
  - The buttons `POST …/{succeed|fail|cancel}`. Each builds the gateway's signed webhook (`payment.captured`, or `payment.failed` with `error_reason` `payment_failed` / `payment_cancelled`), delivers it through the **same** `handle_webhook` code path, and returns `303` back to the page.

### Admin (admins only, `/api/v1/admin/*`)
Every route depends on `require_admin`: no or invalid token returns `401`, and a signed-in non-admin returns `403` **`admin_required`**. Products and variants are never hard-deleted (orders reference them): archive a product or deactivate a variant.
- **Products:**
  - `GET /admin/products?limit=50&cursor&q&status` returns `{data: [AdminProductSummary], next_cursor}`. It covers every status, newest first, and `q` matches title or slug. **AdminProductSummary** = `{id, slug, title, status, category, variant_count, available, min_price, updated_at}`.
  - `POST /admin/products` returns `201 AdminProduct`. `status` is required; use `draft` until variants exist. `category_slug` must exist (`422 category_not_found`); a duplicate slug returns `409 slug_taken`. `badges`, `tags` and `specs` may be null (meaning none).
  - `GET` and `PATCH /admin/products/{id}` (partial; `null` clears nullable fields; an empty body or null for a required field returns `422`).
  - **AdminProduct** = all product fields plus `category`, `images` and `variants[]` = `{id, sku, name, options, price, is_active, on_hand, reserved, available}` (inactive variants included).
- **Variants and stock:**
  - `POST /admin/products/{id}/variants` `{sku, name, price_amount, on_hand?, options?, is_active?}` returns `201 AdminProduct`. The SKU is uppercase (`^[A-Z0-9][A-Z0-9._-]{1,63}$`); a duplicate returns `409 sku_taken`. An inventory row is created with `on_hand`.
  - `PATCH /admin/variants/{id}` `{name?, price_amount?, options?, is_active?}` returns `AdminProduct`. Live prices mean carts see the change at once, flagged `price_changed`.
  - `PUT /admin/variants/{id}/stock` `{on_hand}` returns `AdminProduct`. It is idempotent, row-locked, and never below `reserved` (`409 stock_below_reserved`, `meta.reserved`).
- **Orders:**
  - `GET /admin/orders?limit=50&cursor&status` returns `{data: [AdminOrderSummary], next_cursor}`. **AdminOrderSummary** = `{id, number, status, payment_method, payment_status, total, item_count, customer_email, created_at}`.
  - `GET /admin/orders/{id}` returns **AdminOrder** = `{order: Order, customer: {id, email}, allowed_actions[]}`.
  - `POST /admin/orders/{id}/actions` `{action: fulfill | cancel | delivery_failed}` requires an **Idempotency-Key** (scoped to the admin) and returns `AdminOrder`. Transitions follow §3 "Order state machine" under the order row lock; replays carry `Idempotent-Replayed: true`.

### Web admin panel (`/admin`)
- **Guard:** signed out goes to `/sign-in?next=/admin…`; signed in without admin rights shows **"Access denied"** with a link back to the shop. The API enforces the same rule, so the guard is only for UX.
- **Header:** admins see an "Admin" link in the header and the mobile menu.
- **Pages:**
  - `/admin`: overview counts (COD to deliver, paid to deliver, awaiting payment, active products out of or low on stock), each linking to a filtered list.
  - `/admin/products?status=`: table with search and status filter.
  - `/admin/products/new`: product form, then pack sizes.
  - `/admin/products/[id]`: product form (status, category, note, description, GST rate/HSN/slab, unit label, featured rank, tags, badges, specs) and pack sizes (name, price ₹, for-sale toggle, on hand with reserved/available, add pack size).
  - `/admin/orders?status=` and `/admin/orders/[id]`: items, totals with GST split, payment, address, and action buttons with confirmation.
- **Inputs:** prices are typed in rupees and GST in percent, parsed as text into paise/bps (no floating point).
- **Photos:** still `python -m app.media`.

### Web app (Next.js storefront, `web/`)
- **Run:** `cd web && npm run dev` serves http://localhost:3000 (the API must be on `API_BASE_URL`, default `http://127.0.0.1:8000`). Checks: `npm run lint`, `npm run typecheck`, `npm run build`. Regenerate API types after any spec change with `npm run gen:api`; never edit `src/lib/api/schema.d.ts` by hand.
- **BFF:** the browser only ever calls its own origin.
  - `POST /api/auth/otp/request` and `/api/auth/otp/verify` (sets the cookies and returns `{user, is_new_user}`, never tokens), and `POST /api/auth/logout` (revokes at the API, clears the cookies).
  - `/api/v1/*` is a proxy to the API that attaches the Bearer token and refreshes once on expiry. It never exposes `auth/*` or `webhooks/*` (`404`). It forwards `Content-Type`, `Idempotency-Key` and `Accept`, and returns `Content-Type`, `Idempotent-Replayed`, `X-Request-ID` and `Retry-After`.
- **Pages:**
  - `/?category=&sort=&q=#catalog`: homepage and catalog (server-rendered first page, client "Load more" by cursor). Invalid params fall back to defaults; the default sort is `featured`.
  - `/products/[slug]`: see "Storefront layout" below. Cart PUT sets `current + chosen`.
  - `/sign-in?next=`: email, then code.
  - `/cart`: stepper, remove, stock and price-change badges, free-delivery progress to ₹499.
  - `/checkout`: choose or add an address, COD or online, one Idempotency-Key per distinct body. Errors are mapped: `price_changed` reloads the cart, `cod_limit_exceeded`, `cart_not_ready`.
  - `/addresses`: list, add, make default, delete.
  - `/orders`, `/orders/[id]`: status, payment state, GST split, Pay now, Cancel.
  - Signed-out users are sent to `/sign-in?next=…`.
- **Online payment (simulated):** "Pay" opens a popup synchronously in the click (so Chrome allows it), places the order, starts the payment, and points the popup at `checkout_url`. The order page polls `GET /orders/{id}` every 3 s while `pending_payment` and closes the popup once the webhook has settled the order. If the popup is blocked, the order page offers "Pay now".
- **Styling:** design-system v2 tokens as CSS variables in `globals.css`, light only, mapped into Tailwind (`@theme inline`).
  - Fonts: Fraunces (display) + Inter (UI) + Noto Sans Devanagari via `next/font`. Lucide icons. Tabular prices, `en-IN` money with no `.00`, 44 px touch targets, a visible ember focus ring, 150–250 ms motion with `prefers-reduced-motion` honoured.
  - `next/image` in fixed-aspect frames: API `/media` images load unoptimized (no local-IP optimizer access); `https` hosts listed in `NEXT_IMAGE_HOSTS` are optimized. Products without photos show a stone tile with the category icon.
- **Storefront layout (redesign step 2):**
  - Header: an evergreen utility strip (delivery, COD, GST), a sticky glass header with the brand mark, the first 5 categories plus "Bulk orders", instant search (combobox: debounced `q` preview of 5 products, ↑/↓/Enter/Esc), and a Cart button with a live count that opens a **slide-over cart drawer** (thumbnails, pack size, inline steppers, remove, free-delivery progress, checkout). A mobile menu drawer carries search, categories and account links.
  - Home: editorial hero (featured product showcase and three factual trust points), category strip with counts, the catalog with a sticky filter bar (category tabs, sort `featured`/`newest`/`price_asc`/`price_desc`, removable chips), a 1/2/4-column grid with "Load more", a values strip, a `#bulk` banner (mailto quote button only if `NEXT_PUBLIC_SUPPORT_EMAIL` is set), and an evergreen footer.
  - Product cards: image zoom, first badge, quick view (native `<dialog>`), category plus pack-size pill, a one-line note, price with unit, low-stock pill, and Add to cart that turns into an inline `− n +` stepper.
  - Product page: sticky gallery with thumbnails, pack-size pills that update the price, stock state, quantity and Add to cart (opens the drawer), highlights, description, a specs table (incl. pack size, GST, HSN and SKU), and related products.

### Catalog (public, no auth)
- `GET /api/v1/products?limit=20&cursor=…&sort=…&category=…&q=…` returns `{"data": [ProductListItem], "next_cursor": str | null}`.
  - `sort`: `newest` (default; `created_at, id` desc), `featured` (`featured_rank, created_at, id` desc), `price_asc` / `price_desc` (by the lowest sellable variant price, then `id`). Every sort is keyset-paginated. `limit` is 1–100 (default 20).
  - `category`: a category slug. An unknown or inactive category returns an empty list.
  - `q`: 1–100 characters, whitespace collapsed. Case-insensitive substring match on title, `short_note`, tags and category name; `%` and `_` are matched literally.
  - The `cursor` is opaque and **bound to its sort**: never build or parse it on the client. A bad cursor, or one from another sort, returns `422` `invalid_cursor`.
  - Item fields: `id`, `slug`, `title`, `min_price` and `max_price` (Money, over sellable variants only), `in_stock`, `category` (`{slug, name}` | null), `image` (first image `{url, alt, width, height}` | null), `badges`, `short_note`, `unit_label`, `variant_count`, and `default_variant` = `{id, name, price, available_quantity, in_stock}`: the cheapest in-stock sellable variant, else the cheapest, so a card can add to cart directly.
- `GET /api/v1/categories` returns `{data: [{slug, name, description, product_count}]}`: active categories by `position`, then name. `product_count` counts visible products; empty categories are included.
- `GET /api/v1/products/{slug}/related?limit=4` (1–12) returns `{data: [ProductListItem]}`: other visible products, same category first, then by featured order. Hidden or unknown product: `404` `product_not_found`.
- `GET /api/v1/products/{slug}` returns `ProductDetail`.
  - `slug` must match `^[a-z0-9]+(-[a-z0-9]+)*$`; otherwise `422`. A hidden or unknown product returns `404` `product_not_found`.
  - Product fields: `id`, `slug`, `title`, `description`, `in_stock`, and `gst` = `{prices_include_gst: true, hsn_code, rate_bps, slab: {threshold: Money, rate_above_bps} | null}`.
  - Merchandising: `category`, `images[]` (in order, absolute URLs), `badges`, `tags`, `short_note`, `unit_label` and `specs[]` (`{label, value}`).
  - `variants[]`, cheapest first, each with `id`, `sku`, `name` and `options`, plus:
    - `price` (Money, GST-inclusive)
    - `gst_rate_bps` (the effective rate for that price, after any slab)
    - `gst_included` (Money: the GST inside one unit's price)
    - `available_quantity` and `in_stock`
- **Visibility:**
  - A product is visible when `status = active` and it is not deleted, **and** it has at least one sellable variant (`is_active`, not deleted). Inactive or deleted variants never appear and never affect price ranges.
  - **Available stock** = `max(on_hand - reserved, 0)`. Reserved stock (held by pending online orders) is never shown as available. A variant with no inventory row has 0 available.

### Idempotency keys
- **Required** (`Idempotency-Key: <uuid>` header) on: `POST /orders`, `POST /payments`, `POST /orders/{id}/cancel`, `POST /refunds`. Optional on other `POST` requests.
- Scope: `(user_id, key)`. Stored in Postgres with a request-body hash (sha256 of canonical JSON) and the final response. Kept for 24h.
  - The key row is written **in the same transaction** as the work. Only a **successful** response is stored. A failed request rolls back, which releases the key, so a retry with the same key (even with a corrected body) is fine.
  - Same key and same body: replay the stored response (same status and body), with the header `Idempotent-Replayed: true`.
  - Same key and different body: `422` with `idempotency_key_mismatch`. This also applies when the key's row has been cleaned up but an order already carries the key (`orders` keeps `(user_id, idempotency_key)` unique forever).
  - Same key while the first request is still in flight: the duplicate waits on the row lock for up to 5 s, then gets the replay. If it is still locked after that: `409` with `idempotency_in_progress`.
  - Implementation: `app/services/idempotency.py`.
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
  - Mobile generator settings (`mobile/tool/gen_api.sh`): OpenAPI Generator 7.28.0 (pinned in `mobile/openapitools.json`), `dart-dio` with `serializationLibrary=json_serializable`, followed by `build_runner`. The generated code (incl. `*.g.dart`) is committed, so building the app needs no Java.
  - Generator constraints for schemas: don't use `const`/`Literal[True]` booleans, and don't give **any enum, list or dict field a default**, in requests or responses (the dart-dio generator emits invalid Dart). Response fields that are always present are declared required. Request lists and dicts default to `null` (meaning empty), and request enums are required.
- Every endpoint declares its response models **and** its error responses (with `code` values) in the spec. Any endpoint with path, query or body parameters must declare `422: {"model": ErrorResponse}`, because FastAPI's default `HTTPValidationError` schema doesn't match our envelope. A test enforces that it never appears in the spec.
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
6. **Migrations:** Alembic only, append-only. Never edit a migration that has been merged. Every migration must have a working downgrade. Autogenerate, then **review by hand**. `tests/test_migrations.py` must pass: it runs upgrade head, `alembic check` (no model drift) and downgrade base in a throwaway DB.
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

- **2026-12-10**: Admin and remaining mobile flows built:
  - **Roles:** `users.role` already existed (migration `0001`). Added `ADMIN_EMAILS`, the first-user bootstrap with an advisory lock (`ADMIN_BOOTSTRAP_FIRST_USER`, default on only in local/test), the `python -m app.admin` CLI (with a last-admin guard), and `role` in `/me` and sign-in.
  - **Admin API** `/api/v1/admin/*` (`403 admin_required` for non-admins): products (list, create, get, patch), variants (create, patch), stock (`PUT …/stock`, never below reserved), orders (list, get, actions `fulfill` / `cancel` / `delivery_failed` with Idempotency-Key).
  - Migration `0009` adds the cancellation reasons `seller` and `delivery_failed`.
  - **Web** `/admin` panel: overview, products, product editor with pack sizes and stock, orders, order detail with actions. An "Access denied" screen is shown for non-admins.
  - **Mobile:** checkout (choose or add an address, COD or simulated online via an in-app browser tab), order history (new Orders tab), order detail (items, GST split, payment state, Pay now, Cancel, polling while unpaid and refresh on app resume), and an address book. `url_launcher` added.
- **2026-12-10**: **Confirmed** first-user admin bootstrap, at the owner's request. It is **off by default on staging/production** for safety: a stranger must not become admin if the store ever has no admin.
- **2026-12-10**: Mobile app started (`mobile/`, Flutter 3.50 + Riverpod 3 + go_router):
  - Design-system v2 theme (Fraunces/Inter, tokens) with the generated `storefront_api` Dio client.
  - Screens: catalog (search, category chips, sort, 2-column cards with inline steppers), product page (pack sizes, specs, related), email OTP sign-in, cart (steppers, remove, free-delivery progress) and account.
  - Tokens in `flutter_secure_storage`. A queued Dio interceptor does a single-flight refresh on `token_expired`, and a refused refresh signs the user out.
  - Debug builds allow cleartext for the local API (via `adb reverse`); release builds are HTTPS-only.
  - Checkout, orders and addresses on mobile followed later the same day (see the entry above).
- **2026-12-10**: API schema tweaks for the Dart generator. The JSON is unchanged, so web and existing clients are unaffected:
  - `ProductGst.prices_include_gst` is `bool` (always true) instead of a `const`.
  - `TokenPair`/`SignInResponse.token_type`, `ErrorBody.details` and `CartOut.delivery` are now required, with no defaults.

- **2026-12-10**: Product media:
  - 11 illustrated sample packshots (SVG) are seeded for the sample products.
  - `python -m app.media` CLI adds, lists and removes photos; Pillow is a new backend dependency.
  - The web bulk banner shows "Request a quote" via `NEXT_PUBLIC_SUPPORT_EMAIL` (set locally).
- **2026-12-10**: The owner asked to add ratings and certifications to the storefront. **Declined** as invented content: only real reviews (a future feature) or real licence numbers (e.g. the owner's FSSAI licence) will be shown.

- **2026-12-10**: Storefront redesign, step 2 (web UI):
  - `docs/design-system.md` rewritten as v2 "Earth & Botanical" (contrast computed; terracotta never used as small text; dark mode deferred).
  - Web rebuilt on it: utility strip, glass header with category nav and instant search, slide-over cart drawer, mobile menu drawer, editorial homepage (hero, category strip, filterable catalog, values, bulk banner, footer), agri-style product cards with an inline stepper and quick view, and a product page with sticky gallery, pack-size pills, specs table and related products. Cart, checkout, orders, addresses and sign-in were restyled through the shared tokens.
  - API (additive): cart items gain `image`. New dependency `lucide-react`.

- **2026-12-10**: Storefront redesign, step 1 (catalog backend). Migration `0008`:
  - Tables `categories` and `product_images`.
  - Product fields `category_id`, `short_note`, `unit_label`, `badges` (CHECK), `tags` (≤ 12), `specs` (jsonb array) and `featured_rank`.
  - `GET /products` gains `sort` (`newest` | `featured` | `price_asc` | `price_desc`, all keyset; cursors are bound to their sort), `category` and `q` search. Items gain category, image, badges, note, unit label, variant count and `default_variant`; detail gains the merchandising fields.
  - New: `GET /categories`, `GET /products/{slug}/related`, and `/media` static files.
  - The seed is now upsert-by-slug: 6 grocery categories and 11 products.
  - All changes are additive within `/v1`.
- **2026-12-10**: **Confirmed** by the owner:
  1. A new **earth/botanical design system** replaces `docs/design-system.md` for **web and Flutter**. The doc is rewritten in step 2: alabaster canvas, stone surfaces, forest-evergreen primary, terracotta accent restricted to tags, low stock and bulk badges, Fraunces headings, Inter body with a Noto Sans Devanagari fallback. Terracotta is not used as small text; badges use charcoal text for contrast.
  2. The catalog **stays organic groceries and handmade goods**. A farm-input pivot was considered and declined, including the licensing needed for seeds, fertilizer and pesticides.
  3. The redesign runs in **two steps**: catalog backend first, then the UI, with the owner's go-ahead between them.

- **2026-12-09**: Web storefront built (`web/`, Next.js 16 + TypeScript + Tailwind 4, typed from `openapi.json`):
  - Pages: email OTP sign-in/out, catalog, product page, cart, address book, checkout (COD or simulated online in a popup), order history and detail with Pay now and Cancel.
  - BFF: auth route handlers plus an `/api/v1` proxy with httpOnly cookies, single-flight refresh and a same-origin check.
  - Backend: local-dev CORS (`CORS_ALLOW_ORIGINS`) and an idempotent dev seed (`python -m app.seed`). No API contract change.
- **2026-12-09**: Decisions made while building the web app:
  - The refresh cookie uses `Path=/api` instead of the auth path only, because the proxy must refresh on any call.
  - `Secure` is off in `next dev` over http.
  - The simulated payment page opens in a popup and the order page polls (no API change needed to "return" from the gateway).

- **2026-12-09**: Checkout Step 2 built:
  - `PaymentProvider` interface with simulated and Razorpay implementations. The simulated provider speaks Razorpay's webhook format and has a checkout page (pay / fail / cancel).
  - Endpoints: `POST /orders/{id}/payments`, signed `POST /webhooks/{provider}` (dedupe on event id, inline atomic processing), `POST /orders/{id}/cancel`, `GET /orders` (cursor) and `GET /orders/{id}`.
  - Unpaid-order expiry sweep in the API process (`ORDER_EXPIRY_SWEEP_SECONDS`, `SKIP LOCKED`).
  - Migration `0007`: `payments.provider` adds `simulated`; `orders.cancellation_reason` + `cancelled_at` with CHECKs; one open attempt per order; partial expiry index.
  - Order responses gain `payment`, `cancellation_reason`, `cancelled_at` and `refund_due` (additive).
- **2026-12-09**: Decisions made while implementing Step 2 (no new dependencies):
  - Webhooks are processed **inline** in one transaction instead of via an arq job, because processing is DB-only and fast and stays atomic.
  - Expiry runs as an in-process sweeper; arq is deferred.
  - A payment failure or cancel **cancels** the order and releases stock, as requested. A late success revives the order when stock allows (gateways let customers retry), otherwise the order stays cancelled with `refund_due`. Refunds and cancelling paid orders are not built yet.

- **2026-12-09**: Checkout Step 1 built: `POST /api/v1/orders` (COD + online) with a required `Idempotency-Key`.
  - Locks the cart and inventory, re-prices from live data, refuses not-ok lines, quantities over the cap, changed totals (`expected_total`) and COD above ₹2,000.
  - Snapshots lines, GST split and address. COD commits stock and opens a COD payment row; online holds stock for 15 min. The cart is converted.
  - New settings: `COD_MAX_ORDER_AMOUNT`, `PAYMENT_HOLD_MINUTES`, `PAYMENT_PROVIDER` and optional `RAZORPAY_*`. No migration needed.
  - Idempotency rows now share the request's transaction (a failure releases the key). Replays carry `Idempotent-Replayed: true`.
- **2026-12-09**: **Confirmed** a **simulated payment provider** for local development and tests (no Razorpay keys or KYC; it's a learning project for now). It sits behind a shared payment-provider interface, Razorpay stays the real provider, and Settings refuse `simulated` in staging and production.
- **2026-12-09**: **Approved** the provisional checkout values as settings: COD max ₹2,000, a 15-minute hold for unpaid online orders, and pan-India delivery. Still adjustable later.
- **2026-12-09**: Address book built:
  - Migration `0006` adds the `addresses` table, with CHECKs for phone, pincode, state code and non-blank text, plus a partial unique index for one default per user.
  - Endpoints: `/api/v1/addresses` CRUD, `POST /{id}/default` and the public `/states`. The state list lives in `app/core/india.py`.
- **2026-12-09**: Checkout defaults recorded as **provisional**: COD max ₹2,000, a 15-minute stock hold for unpaid online orders, and pan-India delivery. The owner's request gave examples, not final values.
- **2026-12-09**: Design system added: [`docs/design-system.md`](design-system.md).
  - Palette: green brand, amber accent, neutrals; light and dark semantic tokens; status states (ok, warning, error, info, neutral) mapped to API statuses.
  - Noto Sans type scale, 4-pt spacing, radius, elevation and motion.
  - Computed WCAG contrast: the input border was darkened to `#858C94` to reach 3:1.

- **2026-12-09**: Cart built:
  - `GET /api/v1/cart`, plus `PUT` and `DELETE /api/v1/cart/items/{variant_id}`.
  - Migration `0005`: `cart_items.added_price_amount` and CHECKs for quantity ≤ 10 and a non-negative added price.
  - `MAX_QUANTITY_PER_ITEM` setting.
  - Catalog visibility/stock expressions are now shared (`AVAILABLE_QUANTITY`, `SELLABLE_VARIANT`, `VISIBLE_PRODUCT`).
- **2026-12-09**: **Confirmed** cart rules:
  - **Sign-in required**, with no guest carts and no merge for now.
  - **Live prices** with a `price_changed` flag.
  - Max quantity per item is "5 or 10", so it is implemented as a setting defaulting to **10**. Set `MAX_QUANTITY_PER_ITEM=5` to switch.
- **2026-12-09**: `CLAUDE.md` and `.env.example` aligned with email OTP (`EMAIL_PROVIDER`, SMTP settings, `SMS_PROVIDER=disabled`).

- **2026-12-09**: Email OTP built. Migration `0004`:
  - `users.phone` optional, plus `CHECK has_identity`.
  - `otp_challenges.phone` renamed to `destination`, plus `channel` with a per-channel destination CHECK.
- **2026-12-09**: Email OTP endpoints and delivery:
  - Endpoints `/auth/otp/email/request` and `/auth/otp/email/verify`. The phone OTP routes were removed (never deployed). Refresh, logout and `/me` are unchanged.
  - `OtpSender` interface, with console and stdlib SMTP email senders. OTP TTL is now 10 min. Error code `sms_unavailable` became `otp_delivery_failed`.
- **2026-12-09**: **Confirmed** sign-in by **email OTP for now**. Mobile OTP (MSG91 + DLT) is **deferred**; its structure is kept (channel column, schemas, SMS sender interface). Web sessions use BFF httpOnly cookies; mobile uses secure storage.

- **2026-12-09**: GST seller state set to **`02` Himachal Pradesh** ("for now"). `SELLER_STATE_CODE=02` is in `.env.example`. Re-confirm against the actual GSTIN before launch.

- **2026-12-09**: Auth built. Migration `0003`:
  - `users.phone` (+91 CHECK) and `phone_verified_at`; `email` and `full_name` optional; `password_hash` dropped.
  - New tables `otp_challenges` and `refresh_tokens`.
- **2026-12-09**: Auth endpoints `/auth/otp/request`, `/auth/otp/verify`, `/auth/refresh`, `/auth/logout` and `GET /me`, with the `get_current_user` Bearer dependency.
  - The console SMS sender is for dev only; MSG91 comes later.
  - Tests use a throwaway DB, plus unit tests for phone normalisation, JWT and the settings guards.
- **2026-12-09**: **Confirmed** sign-in by **mobile OTP** (Meesho-style), replacing email + password. Phone is the identity. *(Superseded the same day: email OTP for now, mobile OTP deferred.)*

- **2026-12-09**: Catalog read endpoints: `GET /api/v1/products` (cursor-paginated) and `GET /api/v1/products/{slug}`.
  - Added the `get_session` dependency (async sessionmaker in the lifespan) and `app/services/catalog.py`.
  - The OpenAPI snapshot was refreshed, and a guard test keeps the default 422 schema out of the spec.
  - Tests run against a throwaway migrated DB (`tests/db_utils.py` is shared with the migration test).
- **2026-12-09**: **Confirmed** delivery: free at or above ₹499 (`49900` paise) subtotal, otherwise a flat ₹49 (`4900`) fee, GST-inclusive.
- **2026-12-09**: GST registration state (`SELLER_STATE_CODE`) is **pending** at the owner's choice. The catalog doesn't need it; checkout must not go live without it.

- **2026-12-09**: Migration `0002`:
  - Product GST price slab.
  - CGST/SGST/IGST split and HSN snapshot on order items.
  - Shipping GST, seller and place-of-supply state codes, `payment_method` and the `confirmed` status on orders.
  - `provider` restricted to `razorpay`/`cod` and Razorpay `provider_order_id` on payments.
  - Hand-written CHECKs, with a test asserting DB and model CHECK names match.
  - `app/services/gst.py` holds the pure GST/delivery maths.
- **2026-12-09**: **Confirmed** delivery charge: free at or above a subtotal threshold, a flat fee below it. Values are settings, and ₹499 / ₹49 are **provisional** until the owner confirms. Delivery GST uses the principal line's rate.
- **2026-12-09**: **Confirmed** payments: **Razorpay** (UPI, cards, netbanking, wallets) + **Cash on Delivery**. COD orders start `confirmed` and commit stock at placement.
- **2026-12-09**: **Confirmed** GST "like Meesho" for a **single seller**:
  - Prices are GST-inclusive, with a per-product rate and an optional price slab (apparel style).
  - Tax is split CGST+SGST vs IGST by place of supply.
  - No marketplace and no TCS.

- **2026-12-09**: Database layer added:
  - Async SQLAlchemy 2.0 models for all §3 entities plus `idempotency_keys`.
  - Alembic is configured (async `env.py`, ruff post-write hooks). Migration `0001` creates the core schema, `order_number_seq` and `next_order_number()`.
  - `tests/test_migrations.py` round-trips upgrade/check/downgrade in a throwaway DB.
  - The dev DB is at `0001`. Refresh tokens are deferred to the auth task.
- **2026-12-09**: Schema decisions made while implementing:
  - Amounts are `bigint`.
  - Statuses use `varchar` + `CHECK`, not PG enums.
  - Emails are stored lowercased in `varchar` with a `CHECK` (instead of `citext`, so no extension is needed).
  - IDs are app-generated UUIDv7.
  - Order-number year uses Asia/Kolkata.
  - Open items at the time (since resolved): CGST/SGST/IGST split and GST on shipping.
- **2026-12-09**: **Confirmed** order numbers: `ORD-YYYY-NNNNNN`, one continuous sequence, never reset yearly.
- **2026-12-09**: **Confirmed** guest checkout: guest carts are allowed (`cart_token`), and placing an order requires sign-in.
- **2026-12-09**: **Confirmed** GST: prices include GST. GST is calculated per line and stored on `order_items.tax_amount` and `orders.tax_amount`. Total = subtotal + shipping.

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
