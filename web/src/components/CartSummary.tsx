import { formatINR } from "@/lib/money";
import type { CartOut } from "@/lib/types";

/** Totals + the free-delivery nudge (design-system §6), shared by cart and checkout. */
export function CartSummary({ cart }: { cart: CartOut }) {
  const s = cart.summary;
  const threshold = s.free_delivery_threshold.amount;
  const progress = threshold ? Math.min(100, Math.round((s.subtotal.amount / threshold) * 100)) : 100;
  const row = "flex justify-between py-1";
  return (
    <div className="card p-4">
      {cart.delivery !== "none" && (
        <div className="mb-4">
          {s.amount_to_free_delivery.amount > 0 ? (
            <p className="text-sm text-info">
              Add <strong className="tabular">{formatINR(s.amount_to_free_delivery.amount)}</strong> more for FREE
              delivery
            </p>
          ) : (
            <p className="text-sm font-medium text-ok">✓ You get FREE delivery</p>
          )}
          <div
            className="mt-2 h-2 overflow-hidden rounded-full bg-muted"
            role="progressbar"
            aria-label="Progress to free delivery"
            aria-valuemin={0}
            aria-valuemax={100}
            aria-valuenow={progress}
          >
            <div
              className={`h-full rounded-full transition-[width] duration-200 ${progress >= 100 ? "bg-primary" : "bg-info"}`}
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      )}
      <dl className="tabular text-sm">
        <div className={row}>
          <dt>Subtotal</dt>
          <dd>{formatINR(s.subtotal.amount)}</dd>
        </div>
        <div className={row}>
          <dt>Delivery</dt>
          <dd>{s.delivery_charge.amount ? formatINR(s.delivery_charge.amount) : "FREE"}</dd>
        </div>
        <div className={`${row} border-t border-line pt-2 text-base font-bold`}>
          <dt>Total</dt>
          <dd>{formatINR(s.total.amount)}</dd>
        </div>
        <div className={`${row} text-fg-tertiary`}>
          <dt>Includes GST</dt>
          <dd>{formatINR(s.gst_included.amount)}</dd>
        </div>
      </dl>
    </div>
  );
}
