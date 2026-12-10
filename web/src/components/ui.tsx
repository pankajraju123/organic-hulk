// Presentational pieces shared by server and client components (docs/design-system.md v2).
import { Check, Leaf, Minus, Plus } from "lucide-react";
import Image from "next/image";
import type { ReactNode } from "react";
import { BADGE_LABEL, CategoryIcon } from "@/lib/catalog-ui";
import { formatINR } from "@/lib/money";
import type { Badge as BadgeName, Money, OrderStatus, ProductImageOut } from "@/lib/types";

export type Tone = "ok" | "warning" | "error" | "info" | "neutral";

const TONE: Record<Tone, string> = {
  ok: "text-ok bg-ok-bg border-ok-line",
  warning: "text-warning bg-warning-bg border-warning-line",
  error: "text-error bg-error-bg border-error-line",
  info: "text-info bg-info-bg border-info-line",
  neutral: "text-neutral bg-neutral-bg border-neutral-line",
};
const ICON: Record<Tone, string> = { ok: "✓", warning: "!", error: "✕", info: "i", neutral: "–" };

/** Status pill: colour + icon + text, never colour alone. */
export function Badge({ tone, children }: { tone: Tone; children: ReactNode }) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium ${TONE[tone]}`}
    >
      <span aria-hidden>{ICON[tone]}</span>
      {children}
    </span>
  );
}

const PRODUCT_BADGE: Record<BadgeName, string> = {
  organic: "bg-ok-bg text-ok border-ok-line",
  best_seller: "bg-primary text-on-primary border-primary",
  bulk_save: "bg-accent-tint text-accent-ink border-accent-tint",
  new_arrival: "bg-raised text-fg border-line",
};

/** Merchandising badge (Organic, Best seller, Bulk save, New). */
export function ProductBadge({ badge }: { badge: BadgeName }) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-xs leading-none font-semibold ${PRODUCT_BADGE[badge]}`}
    >
      {badge === "organic" && <Leaf aria-hidden className="size-3" />}
      {BADGE_LABEL[badge]}
    </span>
  );
}

/** Terracotta low-stock pill (accent use is limited to this, bulk and seasonal tags). */
export function LowStockPill({ count }: { count: number }) {
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-accent-tint px-2.5 py-1 text-xs leading-none font-semibold text-accent-ink">
      <span aria-hidden className="size-1.5 rounded-full bg-accent" />
      Only {count} left
    </span>
  );
}

export function Alert({ tone, children }: { tone: Tone; children: ReactNode }) {
  return (
    <div role={tone === "error" ? "alert" : "status"} className={`rounded-xl border p-3 text-sm ${TONE[tone]}`}>
      {children}
    </div>
  );
}

export function Price({ money, large = false, unit }: { money: Money; large?: boolean; unit?: string }) {
  return (
    <span className="tabular text-price">
      <span className={`font-bold ${large ? "text-[1.875rem] leading-9" : "text-[1.0625rem] leading-6"}`}>
        {formatINR(money.amount)}
      </span>
      {unit && <span className="ml-1 text-sm font-normal text-fg-secondary">/ {unit}</span>}
    </span>
  );
}

const ORDER_STATUS: Record<OrderStatus, [Tone, string]> = {
  pending_payment: ["warning", "Awaiting payment"],
  confirmed: ["info", "Order placed"],
  paid: ["info", "Order placed"],
  fulfilled: ["ok", "Delivered"],
  cancelled: ["neutral", "Cancelled"],
  refunded: ["info", "Refunded"],
  partially_refunded: ["info", "Refunded"],
};

export function OrderStatusBadge({ status }: { status: OrderStatus }) {
  const [tone, label] = ORDER_STATUS[status];
  return <Badge tone={tone}>{label}</Badge>;
}

export function Spinner({ label = "Loading…" }: { label?: string }) {
  return (
    <p className="py-12 text-center text-fg-secondary" role="status">
      {label}
    </p>
  );
}

/**
 * Product photo in a fixed-aspect frame (no layout shift), or a stone tile with the category
 * icon when there is no photo. API /media images load directly; https ones use the optimizer.
 */
export function ProductImage({
  image,
  title,
  categorySlug,
  sizes,
  aspect = "aspect-[4/5]",
  zoom = false,
  priority = false,
  rounded = "rounded-xl",
}: {
  image: ProductImageOut | null | undefined;
  title: string;
  categorySlug?: string | null;
  sizes: string;
  aspect?: string;
  zoom?: boolean;
  priority?: boolean;
  rounded?: string;
}) {
  return (
    <div className={`relative w-full overflow-hidden bg-canvas ${aspect} ${rounded}`}>
      {image ? (
        <Image
          src={image.url}
          alt={image.alt}
          fill
          sizes={sizes}
          preload={priority}
          unoptimized={!image.url.startsWith("https://")}
          className={`object-cover ${zoom ? "transition-transform duration-[250ms] ease-(--ease-standard) group-hover:scale-105" : ""}`}
        />
      ) : (
        <div
          role="img"
          aria-label={title}
          className={`absolute inset-0 flex items-center justify-center bg-[radial-gradient(120%_90%_at_30%_20%,var(--bg-raised),var(--bg-canvas)_55%,var(--bg-muted))] ${zoom ? "transition-transform duration-[250ms] ease-(--ease-standard) group-hover:scale-105" : ""}`}
        >
          <CategoryIcon slug={categorySlug} strokeWidth={1.25} className="size-1/3 max-h-28 max-w-28 text-primary/70" />
        </div>
      )}
    </div>
  );
}

export function QuantityStepper({
  value,
  min = 1,
  max,
  onChange,
  disabled = false,
  label,
  size = "md",
}: {
  value: number;
  min?: number;
  max: number;
  onChange: (next: number) => void;
  disabled?: boolean;
  label: string;
  size?: "sm" | "md";
}) {
  const box = size === "sm" ? "size-9" : "size-11";
  const btn = `flex ${box} items-center justify-center rounded-full text-fg transition-colors duration-150 hover:bg-muted disabled:opacity-40 disabled:hover:bg-transparent`;
  return (
    <div
      className="inline-flex items-center rounded-full border border-line-strong bg-raised"
      role="group"
      aria-label={label}
    >
      <button
        type="button"
        className={btn}
        aria-label={value <= min && min === 0 ? "Remove" : "Decrease quantity"}
        disabled={disabled || value <= min}
        onClick={() => onChange(value - 1)}
      >
        <Minus aria-hidden className="size-4" />
      </button>
      <span className="tabular w-8 text-center text-sm font-semibold" aria-live="polite">
        {value}
      </span>
      <button
        type="button"
        className={btn}
        aria-label="Increase quantity"
        disabled={disabled || value >= max}
        onClick={() => onChange(value + 1)}
      >
        <Plus aria-hidden className="size-4" />
      </button>
    </div>
  );
}

export function CheckItem({ children }: { children: ReactNode }) {
  return (
    <li className="flex gap-2">
      <Check aria-hidden className="mt-0.5 size-4 shrink-0 text-primary" />
      <span>{children}</span>
    </li>
  );
}
