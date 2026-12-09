# Design System: Tokens

Shared visual language for the **web storefront (Next.js)** and the **Flutter app** (iOS + Android). It was defined from scratch (2026-12-09) because no external template was provided. It is referenced from [`source-of-truth.md`](source-of-truth.md); changing a token is a SOT change and must be logged in SOT §7.

**Rules**
- Components use **semantic tokens** (`color.text.primary`, `space.4`), never raw hex values or pixel numbers.
- Both platforms consume the same names (CSS custom properties on web, a `ThemeExtension` in Flutter).
- Every text pair below meets **WCAG 2.1 AA**: ≥ 4.5:1 for body text, ≥ 3:1 for large text and essential UI such as borders and focus rings. The ratios in the tables are computed, not estimated. Re-check any new pair before use.
- Brand direction: fresh **green** (organic, trust) as the primary colour, and warm **saffron/amber** for promotions only. The neutrals are clean and quiet so product photos stand out.

---

## 1. Colour

### 1.1 Palette (raw scales: only semantic tokens reference these)
| Scale | 50 | 100 | 200 | 300 | 400 | 500 | 600 | 700 | 800 | 900 |
|---|---|---|---|---|---|---|---|---|---|---|
| green (brand) | `#ECF8F0` | `#D1EEDB` | `#A6DDBA` | `#6FC593` | `#3FA96F` | `#23904F` | `#1A7A43` | `#156338` | `#124F2E` | `#0E3D24` |
| amber (accent) | `#FFF7E6` | `#FFE9BF` | `#FFD98A` | `#FFC65C` | `#FBB02D` | `#F59E0B` | `#D97706` | `#B45309` | `#92400E` | `#78350F` |
| neutral | `#F8F9FA` | `#F1F3F5` | `#E4E7EB` | `#CED4DA` | `#858C94` | `#6B737C` | `#4D555E` | `#363D45` | `#23292F` | `#14181C` |
| red | `#FEF3F2` | `#FEE4E2` | `#FECDCA` | `#FDA29B` | `#F97066` | `#F04438` | `#D92D20` | `#B42318` | `#912018` | `#7A271A` |
| blue | `#EFF8FF` | `#D1E9FF` | `#B2DDFF` | `#84CAFF` | `#53B1FD` | `#2E90FA` | `#1570EF` | `#175CD3` | `#1849A9` | `#194185` |

`neutral.0` = `#FFFFFF`.

### 1.2 Semantic tokens (light / dark)
| Token | Light | Dark | Use |
|---|---|---|---|
| `color.bg.canvas` | neutral.0 `#FFFFFF` | neutral.900 `#14181C` | page / screen background |
| `color.bg.surface` | neutral.0 `#FFFFFF` | neutral.800 `#23292F` | cards, sheets, dialogs |
| `color.bg.muted` | neutral.100 `#F1F3F5` | neutral.700 `#363D45` | input fill, skeletons, chips |
| `color.bg.subtle` | neutral.50 `#F8F9FA` | neutral.800 `#23292F` | section bands, table stripes |
| `color.text.primary` | neutral.900 `#14181C` | neutral.100 `#F1F3F5` | body, headings |
| `color.text.secondary` | neutral.600 `#4D555E` | neutral.300 `#CED4DA` | supporting text, labels |
| `color.text.tertiary` | neutral.500 `#6B737C` | neutral.400 `#858C94`\* | hints, timestamps (≥ 14 px) |
| `color.text.link` | green.700 `#156338` | green.300 `#6FC593` | links, text buttons |
| `color.border.subtle` | neutral.200 `#E4E7EB` | neutral.700 `#363D45` | dividers (decorative) |
| `color.border.strong` | neutral.400 `#858C94` | neutral.500 `#6B737C` | input borders, checkboxes |
| `color.focus` | blue.700 `#175CD3` | blue.300 `#84CAFF` | focus ring (2 px, 2 px offset) |
| `color.primary` | green.600 `#1A7A43` | green.300 `#6FC593` | primary buttons, selected state |
| `color.primary.hover` | green.700 `#156338` | green.200 `#A6DDBA` | hover / pressed |
| `color.on-primary` | `#FFFFFF` | green.900 `#0E3D24` | text/icons on primary |
| `color.accent` | amber.500 `#F59E0B` | amber.400 `#FBB02D` | offer badges, "deal" highlights |
| `color.on-accent` | neutral.900 `#14181C` | neutral.900 `#14181C` | text on accent (never white) |
| `color.price` | neutral.900 `#14181C` | neutral.100 `#F1F3F5` | selling price |
| `color.price.strike` | neutral.500 `#6B737C` | neutral.400 `#858C94` | MRP with strike-through |

\* Dark-mode tertiary text is for secondary metadata only; use `text.secondary` for anything users must read.

### 1.3 Status states
Each status has foreground, background and border tokens. **Never rely on colour alone**: always pair it with an icon and a text label.

| State | `fg` | `bg` | `border` | Icon | Meaning |
|---|---|---|---|---|---|
| `ok` / success | green.700 `#156338` | green.50 `#ECF8F0` | green.200 `#A6DDBA` | check-circle | in stock, paid, delivered, saved |
| `warning` | amber.800 `#92400E` | amber.50 `#FFF7E6` | amber.200 `#FFD98A` | alert-triangle | low stock, price increased, payment pending |
| `error` | red.700 `#B42318` | red.50 `#FEF3F2` | red.200 `#FECDCA` | x-circle | out of stock, failed, validation errors |
| `info` | blue.700 `#175CD3` | blue.50 `#EFF8FF` | blue.200 `#B2DDFF` | info | neutral notices, COD info, delivery ETA |
| `neutral` | neutral.600 `#4D555E` | neutral.100 `#F1F3F5` | neutral.200 `#E4E7EB` | minus-circle | unavailable, cancelled, draft |

Dark mode: `fg` uses the 300 step of the same scale, `bg` uses the 900 step at 40 % opacity over `bg.surface`, and `border` uses the 700 step.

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

### 1.4 Verified contrast (WCAG 2.1)
| Pair | Ratio | Passes |
|---|---|---|
| text.primary on canvas | 17.84 | AAA |
| text.secondary on canvas / on bg.muted | 7.56 / 6.80 | AAA / AA |
| text.tertiary on canvas | 4.81 | AA |
| on-primary on primary / primary.hover | 5.37 / 7.31 | AA / AAA |
| text.link on canvas | 7.31 | AAA |
| on-accent on accent | 8.31 | AAA |
| ok / warning / error / info / neutral fg on their bg | 6.70 / 6.65 / 6.05 / 5.57 / 6.80 | AA |
| border.strong on canvas / on bg.subtle | 3.40 / 3.23 | UI ≥ 3:1 |
| focus on canvas | 5.99 | UI ≥ 3:1 |
| dark: text.primary on canvas / text.secondary on surface | 16.04 / 9.83 | AAA |
| dark: primary on canvas / on-primary on primary | 8.57 / 5.89 | AA |
| dark: border.strong on canvas | 3.71 | UI ≥ 3:1 |

---

## 2. Typography

**Font:** **Noto Sans**, with **Noto Sans Devanagari** as a fallback for Hindi. Both are free, render the ₹ sign, and are available via `next/font/google` and Flutter `google_fonts`. Fallback stack: `"Noto Sans", "Noto Sans Devanagari", system-ui, sans-serif`. Prices use **tabular figures** (`font-variant-numeric: tabular-nums` / `FontFeature.tabularFigures()`).

| Token | Size / line height (px = Flutter logical px) | Weight | Use |
|---|---|---|---|
| `type.display` | 32 / 40 | 700 | hero, empty-state titles |
| `type.h1` | 24 / 32 | 700 | page titles |
| `type.h2` | 20 / 28 | 600 | section titles |
| `type.h3` | 18 / 24 | 600 | card titles, product name on PDP |
| `type.body` | 16 / 24 | 400 | default text, inputs (never smaller on mobile inputs) |
| `type.body.strong` | 16 / 24 | 600 | emphasis, button labels |
| `type.body.sm` | 14 / 20 | 400 | product card titles, secondary text |
| `type.caption` | 12 / 16 | 500 | badges, helper text, legal |
| `type.price.lg` | 24 / 32 | 700 | price on product page |
| `type.price` | 16 / 24 | 700 | price on cards and cart lines |

Respect OS text scaling: don't cap Flutter `textScaler` below 1.3, and use `rem` on the web.

## 3. Spacing (4-point grid)
| Token | px | | Token | px |
|---|---|---|---|---|
| `space.0` | 0 | | `space.6` | 24 |
| `space.1` | 4 | | `space.8` | 32 |
| `space.2` | 8 | | `space.10` | 40 |
| `space.3` | 12 | | `space.12` | 48 |
| `space.4` | 16 | | `space.16` | 64 |
| `space.5` | 20 | | | |

- Screen gutter: `space.4` (mobile), `space.6` (tablet), `space.8` (desktop). Max content width is **1200 px**.
- Product grid gap: `space.3` (mobile), `space.4` (≥ 768 px). Grid columns: 2 (< 600), 3 (≥ 600), 4 (≥ 1024), 5 (≥ 1280).
- **Touch targets ≥ 48 × 48** (Android) / 44 × 44 (iOS), including icon buttons and quantity steppers.

## 4. Radius & elevation
| Token | px | Use |
|---|---|---|
| `radius.none` | 0 | full-bleed images |
| `radius.sm` | 4 | badges, chips |
| `radius.md` | 8 | buttons, inputs, product images |
| `radius.lg` | 12 | cards, sheets |
| `radius.xl` | 16 | bottom-sheet top corners, dialogs |
| `radius.full` | 9999 | pills, avatars, the quantity stepper |

| Token | Shadow (web) | Flutter elevation | Use |
|---|---|---|---|
| `elevation.0` | none | 0 | flat cards with `border.subtle` (default) |
| `elevation.1` | `0 1px 2px rgba(20,24,28,.08)` | 1 | sticky headers, raised cards |
| `elevation.2` | `0 4px 12px rgba(20,24,28,.12)` | 3 | menus, dropdowns, bottom bar |
| `elevation.3` | `0 12px 32px rgba(20,24,28,.16)` | 6 | dialogs, bottom sheets |

## 5. Motion
`motion.fast` 120 ms (hover, press), `motion.base` 200 ms (expand, fade), `motion.slow` 300 ms (sheets, page). Easing is `cubic-bezier(0.2, 0, 0, 1)` (Flutter `Curves.easeOutCubic`). Honour reduced-motion settings (`prefers-reduced-motion` / `MediaQuery.disableAnimations`).

## 6. Content rules tied to the API
- **Money:** the API sends integer **paise**. Display with the `en-IN` locale and Indian grouping (`₹1,23,456`).
  - Show `₹499` when there are no paise, and `₹499.50` otherwise. Never show `.00`.
  - Never do maths on formatted strings; compute in paise.
- **GST:** prices already include GST, so the label is "Inclusive of all taxes". The `gst_included` amount appears only in the price breakdown and on invoices.
- **Delivery nudge:** when `amount_to_free_delivery > 0`, show "Add ₹{x} more for FREE delivery" in the `info` state.
- **Errors:** show the API `error.message` and map `error.code` for special UI (e.g. `insufficient_stock`, which can use `meta.available`). Never show `request_id` except in a "copy details" support action.

## 7. Implementation
- **Web:** expose the tokens as CSS custom properties on `:root` and `[data-theme="dark"]`. If you use Tailwind, map its theme to these variables (`colors.primary = "var(--color-primary)"`) rather than to raw hex values.
- **Flutter:**
  - Build `ColorScheme` from the semantic tokens (`primary`, `onPrimary`, `surface`, `error`…).
  - Add a `ThemeExtension<AppTokens>` for the tokens that Material has no slot for: status `fg`/`bg`/`border`, `price`, `price.strike`, `accent`, spacing and radius.
  - Use `ThemeMode.system`.
- **Source of truth for values:** this file, until a `design/tokens.json` is introduced. If that file is added, it becomes the source, and both platforms generate their tokens from it.
