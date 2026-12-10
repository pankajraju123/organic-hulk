# Design System: Tokens (v2, "Earth & Botanical")

Shared visual language for the **web storefront (Next.js)** and the **Flutter app** (iOS + Android). v2 (2026-12-10) replaces the v1 green/Noto system at the owner's request: editorial warmth for an organic-groceries and handmade-goods store. It is referenced from [`source-of-truth.md`](source-of-truth.md); changing a token is a SOT change and must be logged in SOT §7.

**Rules**
- Components use **semantic tokens** (`color.text.primary`, `space.4`), never raw hex values or pixel numbers.
- Both platforms consume the same names (CSS custom properties on web, a `ThemeExtension` in Flutter).
- Every pair below meets **WCAG 2.1 AA**: ≥ 4.5:1 for text, ≥ 3:1 for large text and essential UI (input borders, focus rings). Ratios are computed, not estimated. Re-check any new pair before use.
- Direction: a warm alabaster canvas (never pure white for page backgrounds), soft stone surfaces with crisp hairlines, deep forest evergreen for brand and actions, and terracotta used **only** for seasonal tags, low-stock alerts and Bulk Save badges.
- **Light theme only** in v2. Dark mode is deferred; platforms set `color-scheme: light` / `ThemeMode.light` until dark tokens are defined.

---

## 1. Colour

### 1.1 Palette (raw values: only semantic tokens reference these)
| Name | Hex | Name | Hex |
|---|---|---|---|
| alabaster | `#FAF9F5` | evergreen | `#1B4332` |
| stone | `#F2EFE9` | evergreen.deep (hover) | `#143326` |
| stone.line | `#E2DDD3` | evergreen.night (footer) | `#14281D` |
| stone.strong | `#8C877B` | terracotta | `#C26D1F` |
| charcoal | `#181C18` | terracotta.ink | `#8A4A12` |
| olive-slate | `#525B52` | terracotta.tint | `#F6E7D8` |
| sage-grey | `#646B63` | ember (focus) | `#B5611A` |
| white | `#FFFFFF` (inputs and drawers only) | apricot (on dark) | `#E8A15C` |

### 1.2 Semantic tokens
| Token | Value | Use |
|---|---|---|
| `color.bg.canvas` | alabaster `#FAF9F5` | page background |
| `color.bg.surface` | stone `#F2EFE9` | cards, panels, filter bar |
| `color.bg.raised` | white `#FFFFFF` | inputs, drawers, menus (sits on stone) |
| `color.bg.inverse` | evergreen `#1B4332` | utility strip, promo banner |
| `color.bg.footer` | evergreen.night `#14281D` | footer |
| `color.border.subtle` | stone.line `#E2DDD3` | 1 px hairlines (decorative) |
| `color.border.strong` | stone.strong `#8C877B` | input borders, checkboxes (3.40 on canvas, 3.12 on stone) |
| `color.text.primary` | charcoal `#181C18` | body, headings |
| `color.text.secondary` | olive-slate `#525B52` | specs, metadata, labels |
| `color.text.tertiary` | sage-grey `#646B63` | hints, timestamps |
| `color.text.link` | evergreen `#1B4332` | links, text buttons |
| `color.text.on-inverse` | alabaster `#FAF9F5` | text on evergreen / footer |
| `color.text.on-inverse.muted` | `#CFE0D3` (strip), `#B8C4B9` (footer) | secondary text on dark |
| `color.primary` | evergreen `#1B4332` | primary buttons, selected states |
| `color.primary.hover` | evergreen.deep `#143326` | hover / pressed |
| `color.on-primary` | alabaster `#FAF9F5` | text on primary |
| `color.accent` | terracotta `#C26D1F` | accent fills (dots, bars); text on it is charcoal (4.52) |
| `color.accent.ink` | terracotta.ink `#8A4A12` | accent **text** (6.50 on canvas) |
| `color.accent.tint` | terracotta.tint `#F6E7D8` | accent badge background (with accent.ink: 5.65) |
| `color.accent.on-inverse` | apricot `#E8A15C` | accent text on evergreen (5.11) |
| `color.focus` | ember `#B5611A` | focus ring, 2 px with 2 px offset (4.25 on canvas) |
| `color.focus.on-inverse` | apricot `#E8A15C` | focus ring on dark surfaces |
| `color.price` | charcoal `#181C18` | selling price |

Terracotta `#C26D1F` is **never** used for small text (3.62 on canvas) or with white text (3.82).

### 1.3 Status states
Each status has foreground, background and border tokens. **Never rely on colour alone**: always pair it with an icon and a text label.

| State | `fg` | `bg` | `border` | fg on bg | Meaning |
|---|---|---|---|---|---|
| `ok` | `#1B4332` | `#E3EEE6` | `#B7D3C0` | 9.31 | in stock, paid, delivered, saved |
| `warning` | `#8A4A12` | `#F8EBDD` | `#E9C9A6` | 5.84 | low stock, price increased, payment pending |
| `error` | `#A3271B` | `#F9E6E2` | `#EBBDB5` | 6.09 | out of stock, failed, validation errors |
| `info` | `#1F4E6B` | `#E4EEF3` | `#B9D2DF` | 7.55 | notices, COD info, delivery nudges |
| `neutral` | `#525B52` | `#ECE8E0` | `#D9D3C7` | 5.77 | unavailable, cancelled, draft |

**API status → visual state** (keep the apps consistent):
| API value | State | Label (en) |
|---|---|---|
| cart line `ok` | ok | In stock |
| cart line `insufficient_stock` | warning | Only {available} left |
| cart line `out_of_stock` | error | Out of stock |
| cart line `unavailable` | neutral | No longer available |
| `price_changed`, live < added | ok | Price dropped by ₹{diff} |
| `price_changed`, live > added | warning | Price increased by ₹{diff} |
| order `pending_payment` | warning | Awaiting payment |
| order `confirmed` / `paid` | info | Order placed |
| order `fulfilled` | ok | Delivered |
| order `cancelled` | neutral | Cancelled |
| order `refunded` / `partially_refunded` | info | Refunded |

### 1.4 Merchandising badges (`products.badges`)
Pills (`radius.full`), caption type, always with a text label.
| Badge | Style |
|---|---|
| `organic` | ok colours, leaf icon, "Organic" |
| `best_seller` | primary fill, on-primary text, "Best seller" |
| `bulk_save` | accent.tint bg, accent.ink text, "Bulk save" |
| `new_arrival` | raised bg, border.subtle, text.primary, "New" |
| low stock (≤ 5) | accent.tint bg, accent.ink text, "Only {n} left" |

---

## 2. Typography
| Role | Family | Fallback |
|---|---|---|
| Display / headings | **Fraunces** (variable, optical size), weight 600, tracking `-0.02em` | Georgia, serif |
| UI / body | **Inter** | **Noto Sans Devanagari** (Hindi), system-ui, sans-serif |

All are free Google fonts (`next/font/google`, Flutter `google_fonts`). **Tabular figures everywhere numbers align**: prices, pack sizes, quantities, discounts, totals (`font-variant-numeric: tabular-nums` / `FontFeature.tabularFigures()`).

| Token | Size / line height (px) | Family / weight | Use |
|---|---|---|---|
| `type.display` | 56 / 60 (mobile 38 / 44) | Fraunces 600 | hero headline |
| `type.h1` | 32 / 38 | Fraunces 600 | page titles |
| `type.h2` | 28 / 34 | Fraunces 600 | section titles |
| `type.h3` | 18 / 24 | Inter 600 | card titles, product name in lists |
| `type.eyebrow` | 12 / 16, uppercase, tracking 0.08em | Inter 600 | section eyebrows, pills |
| `type.body` | 16 / 24 | Inter 400 | default text, inputs (never smaller on mobile inputs) |
| `type.body.strong` | 16 / 24 | Inter 600 | emphasis, button labels |
| `type.body.sm` | 14 / 20 | Inter 400 | metadata, secondary text |
| `type.caption` | 12 / 16 | Inter 500 | badges, helper text, legal |
| `type.price.lg` | 30 / 36 | Inter 700, tabular | price on product page |
| `type.price` | 17 / 24 | Inter 700, tabular | price on cards and cart lines |

Respect OS text scaling (don't cap Flutter `textScaler` below 1.3; use `rem` on the web).

## 3. Spacing (4-point grid)
| Token | px | | Token | px |
|---|---|---|---|---|
| `space.1` | 4 | | `space.8` | 32 |
| `space.2` | 8 | | `space.10` | 40 |
| `space.3` | 12 | | `space.12` | 48 |
| `space.4` | 16 | | `space.16` | 64 |
| `space.5` | 20 | | `space.20` | 80 |
| `space.6` | 24 | | `space.24` | 96 |

- Page sections: `space.16`–`space.24` vertical rhythm (mobile `space.12`).
- Screen gutter: `space.4` (mobile), `space.6` (tablet), `space.8` (desktop). Max content width **1280 px**.
- Product grid: 1 column (< 640), 2 (≥ 640), 4 (≥ 1024); gap `space.4`–`space.6`.
- **Touch targets ≥ 44 × 44** (iOS) / 48 × 48 (Android), including steppers and icon buttons.

## 4. Radius, borders & elevation
| Token | px | Use |
|---|---|---|
| `radius.xl` | 12 | buttons, inputs, image frames inside cards |
| `radius.2xl` | 16 | cards, panels, blocks inside drawers |
| `radius.3xl` | 24 | feature banners, hero frame |
| `radius.full` | 9999 | pills, badges, the quantity stepper |

Prefer **1 px hairlines** (`border.subtle`) over shadows. Shadows are layered and subtle:
| Token | Shadow (web) | Flutter elevation | Use |
|---|---|---|---|
| `elevation.0` | none, hairline border | 0 | cards (default) |
| `elevation.1` | `0 1px 2px rgba(24,28,24,.05), 0 1px 1px rgba(24,28,24,.04)` | 1 | sticky header, hovered card |
| `elevation.2` | `0 8px 24px -6px rgba(24,28,24,.12), 0 2px 6px rgba(24,28,24,.06)` | 3 | menus, search preview, floating badge |
| `elevation.3` | `0 24px 48px -12px rgba(24,28,24,.25)` | 8 | drawers, dialogs |

## 5. Motion
`motion.fast` 150 ms (hover, press), `motion.base` 200 ms (fade, expand), `motion.slow` 250 ms (drawers, image zoom). Easing `cubic-bezier(0.2, 0, 0, 1)` (Flutter `Curves.easeOutCubic`). Product images zoom to `scale(1.05)` on card hover. Honour `prefers-reduced-motion` / `MediaQuery.disableAnimations`: no zoom or slide, instant state changes.

## 6. Content rules tied to the API
- **Money:** the API sends integer **paise**. Display with `en-IN` grouping (`₹1,23,456`); `₹499` with no paise, `₹499.50` otherwise, never `.00`. Never do maths on formatted strings.
- **Units:** price suffix from `unit_label` ("₹189 / bag"); pack size from the variant `name` ("1 kg").
- **GST:** prices include GST, so the label is "Inclusive of all taxes". GST amounts appear only in breakdowns and invoices.
- **Delivery nudge:** when `amount_to_free_delivery > 0`, show "Add ₹{x} more for FREE delivery" in the `info` state with a progress bar.
- **Claims:** trust copy states only what the store actually does (free delivery threshold, COD limit, GST-inclusive prices). No invented ratings or certifications.
- **Errors:** show the API `error.message`; map `error.code` for special UI. Never show `request_id` except in a "copy details" support action.
- **Images:** always reserve space from the image's `width`/`height` (or a fixed aspect box). Products without photos show a stone tile with the category icon.

## 7. Implementation
- **Web:** tokens are CSS custom properties on `:root` in `web/src/app/globals.css`, mapped into Tailwind via `@theme inline` (e.g. `bg-surface`, `text-ink-secondary`, `rounded-2xl`). Fonts via `next/font/google` (`--font-display`, `--font-sans`). Icons: Lucide.
- **Flutter:** build `ColorScheme` from the semantic tokens (`primary`, `onPrimary`, `surface`, `error`…); add a `ThemeExtension<AppTokens>` for status colours, accent, price, spacing and radius; `ThemeMode.light` until dark tokens exist. Icons: Lucide (`lucide_icons`, same names).
- **Source of truth for values:** this file, until a `design/tokens.json` is introduced; if added, both platforms generate their tokens from it.
