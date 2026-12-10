"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api, ApiError, newIdempotencyKey } from "@/lib/client/api";
import { formatDateTime, formatINR, formatRate } from "@/lib/money";
import type { AdminOrder, AdminOrderAction } from "@/lib/types";
import { AddressText } from "../AddressForm";
import { Alert, Badge, OrderStatusBadge, Spinner } from "../ui";

const ACTIONS: Record<AdminOrderAction, { label: string; confirm: string; primary: boolean }> = {
  fulfill: {
    label: "Mark delivered",
    confirm: "Mark this order as delivered? For COD this also records the cash as collected.",
    primary: true,
  },
  cancel: {
    label: "Cancel order",
    confirm: "Cancel this order? Stock goes back on sale and the customer sees it as cancelled.",
    primary: false,
  },
  delivery_failed: {
    label: "COD not delivered",
    confirm: "Mark this COD order as returned undelivered? It is cancelled and the stock goes back.",
    primary: false,
  },
};

const REASONS: Record<string, string> = {
  customer: "Cancelled by the customer",
  payment_failed: "Payment failed or was cancelled",
  payment_expired: "Not paid in time",
  seller: "Cancelled by the store",
  delivery_failed: "COD returned undelivered",
};

export function AdminOrderView({ id }: { id: string }) {
  const [data, setData] = useState<AdminOrder | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState<AdminOrderAction | null>(null);

  useEffect(() => {
    api<AdminOrder>(`/admin/orders/${id}`).then(setData, (e) =>
      setError(e instanceof ApiError ? e.message : "Could not load the order."),
    );
  }, [id]);

  async function act(action: AdminOrderAction) {
    if (!confirm(ACTIONS[action].confirm)) return;
    setBusy(action);
    setError(null);
    try {
      setData(
        await api<AdminOrder>(`/admin/orders/${id}/actions`, {
          method: "POST",
          body: { action },
          idempotencyKey: newIdempotencyKey(),
        }),
      );
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not update the order.");
    } finally {
      setBusy(null);
    }
  }

  if (!data) return error ? <Alert tone="error">{error}</Alert> : <Spinner />;
  const o = data.order;
  const g = o.gst;
  const row = "flex justify-between py-1";

  return (
    <>
      <Link href="/admin/orders" className="btn-text mb-2 -ml-2 text-sm">
        ← All orders
      </Link>
      <div className="flex flex-wrap items-center gap-3">
        <h1 className="h1">{o.number}</h1>
        <OrderStatusBadge status={o.status} />
      </div>
      <p className="mt-1 text-sm text-fg-tertiary">
        Placed {formatDateTime(o.created_at)} by {data.customer.email ?? "unknown"}
      </p>

      <div className="mt-6 flex flex-wrap gap-3">
        {data.allowed_actions.length === 0 && (
          <p className="text-sm text-fg-secondary">No actions available for this order.</p>
        )}
        {data.allowed_actions.map((a) => (
          <button
            key={a}
            type="button"
            disabled={busy !== null}
            onClick={() => act(a)}
            className={ACTIONS[a].primary ? "btn-primary" : "btn-secondary"}
          >
            {busy === a ? "Saving…" : ACTIONS[a].label}
          </button>
        ))}
      </div>
      {o.status === "pending_payment" && (
        <p className="mt-2 text-sm text-fg-secondary">
          Online orders become “paid” only when the payment gateway confirms; they can be delivered after that.
        </p>
      )}
      {error && (
        <div className="mt-4">
          <Alert tone="error">{error}</Alert>
        </div>
      )}
      {o.cancellation_reason && (
        <div className="mt-4">
          <Alert tone="neutral">
            {REASONS[o.cancellation_reason] ?? o.cancellation_reason}
            {o.cancelled_at && ` · ${formatDateTime(o.cancelled_at)}`}
          </Alert>
        </div>
      )}
      {o.refund_due && (
        <div className="mt-4">
          <Alert tone="warning">A payment succeeded for this cancelled order: refund it from the gateway dashboard.</Alert>
        </div>
      )}

      <div className="mt-8 grid gap-6 lg:grid-cols-[1fr_340px]">
        <section className="card divide-y divide-line">
          {o.items.map((i) => (
            <div key={i.variant_id} className="tabular flex justify-between gap-4 p-4 text-sm">
              <div>
                <p className="font-semibold">{i.title}</p>
                <p className="text-fg-secondary">
                  {i.sku} · {formatINR(i.unit_price.amount)} × {i.quantity} · GST {formatRate(i.gst_rate_bps)}
                </p>
              </div>
              <span className="font-semibold">{formatINR(i.line_total.amount)}</span>
            </div>
          ))}
        </section>
        <aside className="space-y-4">
          <div className="card p-4">
            <dl className="tabular text-sm">
              <div className={row}><dt>Subtotal</dt><dd>{formatINR(o.subtotal.amount)}</dd></div>
              <div className={row}><dt>Delivery</dt><dd>{o.delivery_charge.amount ? formatINR(o.delivery_charge.amount) : "FREE"}</dd></div>
              <div className={`${row} border-t border-line pt-2 text-base font-bold`}><dt>Total</dt><dd>{formatINR(o.total.amount)}</dd></div>
              <div className={`${row} text-fg-tertiary`}><dt>GST included</dt><dd>{formatINR(g.total.amount)}</dd></div>
              {g.supply_type === "intra_state" ? (
                <>
                  <div className={`${row} pl-3 text-fg-tertiary`}><dt>CGST</dt><dd>{formatINR(g.cgst.amount)}</dd></div>
                  <div className={`${row} pl-3 text-fg-tertiary`}><dt>SGST</dt><dd>{formatINR(g.sgst.amount)}</dd></div>
                </>
              ) : (
                <div className={`${row} pl-3 text-fg-tertiary`}><dt>IGST</dt><dd>{formatINR(g.igst.amount)}</dd></div>
              )}
            </dl>
          </div>
          <div className="card space-y-2 p-4 text-sm">
            <h2 className="font-semibold">Payment</h2>
            <p>{o.payment_method === "cod" ? "Cash on Delivery" : "Online"}</p>
            {o.payment ? (
              <Badge tone={o.payment.status === "succeeded" ? "ok" : o.payment.status === "failed" ? "error" : "warning"}>
                {o.payment.provider} · {o.payment.status.replace("_", " ")}
              </Badge>
            ) : (
              <Badge tone="warning">Not started</Badge>
            )}
          </div>
          <div className="card space-y-2 p-4">
            <h2 className="text-sm font-semibold">Ship to</h2>
            <AddressText a={o.shipping_address} />
          </div>
        </aside>
      </div>
    </>
  );
}
