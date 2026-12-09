// Small presentational pieces shared by pages (tokens: docs/design-system.md).
import type { ReactNode } from "react";
import { formatINR } from "@/lib/money";
import type { Money, OrderStatus } from "@/lib/types";

export type Tone = "ok" | "warning" | "error" | "info" | "neutral";

const TONE: Record<Tone, string> = {
  ok: "text-ok bg-ok-bg border-ok-line",
  warning: "text-warning bg-warning-bg border-warning-line",
  error: "text-error bg-error-bg border-error-line",
  info: "text-info bg-info-bg border-info-line",
  neutral: "text-neutral bg-neutral-bg border-neutral-line",
};
const ICON: Record<Tone, string> = { ok: "✓", warning: "!", error: "✕", info: "i", neutral: "–" };

export function Badge({ tone, children }: { tone: Tone; children: ReactNode }) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-sm border px-2 py-0.5 text-xs font-medium ${TONE[tone]}`}
    >
      <span aria-hidden>{ICON[tone]}</span>
      {children}
    </span>
  );
}

export function Alert({ tone, children }: { tone: Tone; children: ReactNode }) {
  return (
    <div role={tone === "error" ? "alert" : "status"} className={`rounded-md border p-3 text-sm ${TONE[tone]}`}>
      {children}
    </div>
  );
}

export function Price({ money, large = false }: { money: Money; large?: boolean }) {
  return (
    <span className={`tabular font-bold text-price ${large ? "text-2xl leading-8" : "text-base"}`}>
      {formatINR(money.amount)}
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
    <p className="py-8 text-center text-fg-secondary" role="status">
      {label}
    </p>
  );
}

/** Image placeholder until the catalog has images: initials on a brand tint. */
export function ProductTile({ title, size = "md" }: { title: string; size?: "md" | "lg" }) {
  const initials = title
    .split(/\s+/)
    .slice(0, 2)
    .map((w) => w[0])
    .join("")
    .toUpperCase();
  return (
    <div
      aria-hidden
      className={`flex aspect-square w-full items-center justify-center rounded-md bg-ok-bg font-bold text-ok ${size === "lg" ? "text-6xl" : "text-3xl"}`}
    >
      {initials}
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
}: {
  value: number;
  min?: number;
  max: number;
  onChange: (next: number) => void;
  disabled?: boolean;
  label: string;
}) {
  const btn =
    "flex size-12 items-center justify-center text-xl font-semibold text-fg disabled:opacity-40";
  return (
    <div className="inline-flex items-center rounded-full border border-line-strong" role="group" aria-label={label}>
      <button type="button" className={btn} aria-label="Decrease quantity" disabled={disabled || value <= min} onClick={() => onChange(value - 1)}>
        −
      </button>
      <span className="tabular w-8 text-center font-semibold" aria-live="polite">
        {value}
      </span>
      <button type="button" className={btn} aria-label="Increase quantity" disabled={disabled || value >= max} onClick={() => onChange(value + 1)}>
        +
      </button>
    </div>
  );
}
