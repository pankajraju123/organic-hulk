import { Truck } from "lucide-react";
import { formatINR } from "@/lib/money";
import type { CartOut } from "@/lib/types";

/** Free-delivery progress (design-system §6): "Add ₹x more for FREE delivery". */
export function DeliveryProgress({ cart }: { cart: CartOut }) {
  const s = cart.summary;
  if (cart.delivery === "none") return null;
  const threshold = s.free_delivery_threshold.amount;
  const progress = threshold ? Math.min(100, Math.round((s.subtotal.amount / threshold) * 100)) : 100;
  const done = s.amount_to_free_delivery.amount <= 0;
  return (
    <div className={`rounded-2xl border p-3 ${done ? "border-ok-line bg-ok-bg" : "border-info-line bg-info-bg"}`}>
      <p className={`flex items-center gap-2 text-sm ${done ? "font-medium text-ok" : "text-info"}`}>
        <Truck aria-hidden className="size-4 shrink-0" />
        {done ? (
          "You've unlocked FREE delivery"
        ) : (
          <span>
            Add <strong className="tabular">{formatINR(s.amount_to_free_delivery.amount)}</strong> more for FREE delivery
          </span>
        )}
      </p>
      <div
        className="mt-2 h-1.5 overflow-hidden rounded-full bg-raised"
        role="progressbar"
        aria-label="Progress to free delivery"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={progress}
      >
        <div
          className="h-full rounded-full bg-primary transition-[width] duration-200 ease-(--ease-standard)"
          style={{ width: `${progress}%` }}
        />
      </div>
    </div>
  );
}

/** Totals, shared by the cart drawer, cart page and checkout. */
export function CartSummary({ cart, progress = true }: { cart: CartOut; progress?: boolean }) {
  const s = cart.summary;
  const row = "flex justify-between py-1";
  return (
    <div className="space-y-4">
      {progress && <DeliveryProgress cart={cart} />}
      <dl className="tabular text-sm">
        <div className={row}>
          <dt className="text-fg-secondary">Subtotal</dt>
          <dd>{formatINR(s.subtotal.amount)}</dd>
        </div>
        <div className={row}>
          <dt className="text-fg-secondary">Delivery</dt>
          <dd>{s.delivery_charge.amount ? formatINR(s.delivery_charge.amount) : "FREE"}</dd>
        </div>
        <div className={`${row} mt-1 border-t border-line pt-3 text-base font-bold`}>
          <dt>Total</dt>
          <dd>{formatINR(s.total.amount)}</dd>
        </div>
        <div className={`${row} text-xs text-fg-tertiary`}>
          <dt>Inclusive of GST</dt>
          <dd>{formatINR(s.gst_included.amount)}</dd>
        </div>
      </dl>
    </div>
  );
}
