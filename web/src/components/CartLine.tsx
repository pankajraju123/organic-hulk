"use client";
import { Trash2 } from "lucide-react";
import Link from "next/link";
import { useStore } from "@/lib/client/store";
import { formatINR } from "@/lib/money";
import type { CartItemOut } from "@/lib/types";
import { Badge, LowStockPill, ProductImage, QuantityStepper } from "./ui";

function Status({ item }: { item: CartItemOut }) {
  switch (item.status) {
    case "insufficient_stock":
      return <LowStockPill count={item.available_quantity} />;
    case "out_of_stock":
      return <Badge tone="error">Out of stock</Badge>;
    case "unavailable":
      return <Badge tone="neutral">No longer available</Badge>;
    default:
      return null;
  }
}

function PriceChange({ item }: { item: CartItemOut }) {
  if (!item.price_changed) return null;
  const diff = item.unit_price.amount - item.added_unit_price.amount;
  return diff < 0 ? (
    <Badge tone="ok">Price dropped by {formatINR(-diff)}</Badge>
  ) : (
    <Badge tone="warning">Price increased by {formatINR(diff)}</Badge>
  );
}

/** One cart line with thumbnail, pack size, inline stepper and status (drawer + cart page). */
export function CartLine({ item, onNavigate }: { item: CartItemOut; onNavigate?: () => void }) {
  const { setQuantity, busyVariant } = useStore();
  const busy = busyVariant === item.variant_id;
  const sellable = item.status !== "unavailable" && item.max_quantity > 0;
  return (
    <li className="flex gap-3 py-4">
      <Link href={`/products/${item.product_slug}`} onClick={onNavigate} className="w-20 shrink-0" tabIndex={-1} aria-hidden>
        <ProductImage image={item.image} title={item.product_title} sizes="80px" aspect="aspect-square" />
      </Link>
      <div className="min-w-0 flex-1">
        <div className="flex justify-between gap-3">
          <div className="min-w-0">
            <Link href={`/products/${item.product_slug}`} onClick={onNavigate} className="line-clamp-2 text-sm font-semibold hover:underline">
              {item.product_title}
            </Link>
            <p className="tabular mt-0.5 text-xs text-fg-secondary">
              {item.variant_name} · {formatINR(item.unit_price.amount)} each
            </p>
          </div>
          <span className="tabular text-sm font-bold">{formatINR(item.line_total.amount)}</span>
        </div>
        <div className="mt-1.5 flex flex-wrap gap-1.5">
          <Status item={item} />
          <PriceChange item={item} />
        </div>
        <div className="mt-2 flex flex-wrap items-center gap-2">
          {sellable && (
            <QuantityStepper
              size="sm"
              label={`Quantity of ${item.product_title}`}
              value={item.quantity}
              max={Math.max(item.max_quantity, item.quantity)}
              disabled={busy}
              onChange={(q) => setQuantity(item.variant_id, q)}
            />
          )}
          {item.status === "insufficient_stock" && item.max_quantity > 0 && (
            <button type="button" className="btn-text min-h-9 text-xs" disabled={busy} onClick={() => setQuantity(item.variant_id, item.max_quantity)}>
              Reduce to {item.max_quantity}
            </button>
          )}
          <button
            type="button"
            className="ml-auto flex size-9 items-center justify-center rounded-full text-fg-tertiary hover:bg-error-bg hover:text-error"
            aria-label={`Remove ${item.product_title}`}
            disabled={busy}
            onClick={() => setQuantity(item.variant_id, 0)}
          >
            <Trash2 aria-hidden className="size-4" />
          </button>
        </div>
      </div>
    </li>
  );
}
