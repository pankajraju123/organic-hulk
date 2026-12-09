"use client";
import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { api, ApiError, newIdempotencyKey } from "@/lib/client/api";
import { closePaymentWindow, openPaymentWindow, pointPaymentWindow } from "@/lib/client/payment-window";
import { formatDateTime, formatINR, formatRate } from "@/lib/money";
import type { OrderOut, PaymentSessionOut } from "@/lib/types";
import { AddressText } from "./AddressForm";
import { Alert, Badge, OrderStatusBadge, Spinner, type Tone } from "./ui";

const POLL_MS = 3000;
const PAYMENT_STATUS: Record<string, [Tone, string]> = {
  requires_action: ["warning", "Waiting for payment"],
  processing: ["warning", "Processing"],
  succeeded: ["ok", "Paid"],
  failed: ["error", "Failed"],
  refunded: ["info", "Refunded"],
  partially_refunded: ["info", "Partly refunded"],
};
const CANCEL_REASON: Record<string, string> = {
  customer: "You cancelled this order.",
  payment_failed: "The payment failed or was cancelled, so the order was cancelled.",
  payment_expired: "The order was not paid in time, so it was cancelled.",
};

export function OrderDetail({ id, justPlaced }: { id: string; justPlaced: boolean }) {
  const [order, setOrder] = useState<OrderOut | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [payError, setPayError] = useState<string | null>(null);
  const wasPending = useRef(false);

  const apply = useCallback((next: OrderOut) => {
    setOrder(next);
    if (next.status === "pending_payment") wasPending.current = true;
    else if (wasPending.current) closePaymentWindow(); // settled by the gateway webhook
  }, []);
  const fail = useCallback(
    (e: unknown) => setError(e instanceof ApiError ? e.message : "Could not load the order."),
    [],
  );
  const load = useCallback(
    () => api<OrderOut>(`/orders/${id}`).then(apply, fail),
    [id, apply, fail],
  );

  useEffect(() => {
    api<OrderOut>(`/orders/${id}`).then(apply, fail);
  }, [id, apply, fail]);

  // While unpaid, poll: the order changes only when the gateway's webhook arrives.
  const pending = order?.status === "pending_payment";
  useEffect(() => {
    if (!pending) return;
    const timer = setInterval(() => void load(), POLL_MS);
    return () => clearInterval(timer);
  }, [pending, load]);

  async function payNow() {
    openPaymentWindow(); // inside the click, so Chrome allows the popup
    setPayError(null);
    try {
      const session = await api<PaymentSessionOut>(`/orders/${id}/payments`, {
        method: "POST",
        idempotencyKey: newIdempotencyKey(),
      });
      if (!session.checkout_url || !pointPaymentWindow(session.checkout_url)) {
        closePaymentWindow();
        setPayError("Allow pop-ups for this site, then press Pay now again.");
      }
    } catch (e) {
      closePaymentWindow();
      setPayError(e instanceof ApiError ? e.message : "Could not start the payment.");
      void load();
    }
  }

  async function cancel() {
    if (!confirm("Cancel this order?")) return;
    setBusy(true);
    try {
      setOrder(
        await api<OrderOut>(`/orders/${id}/cancel`, { method: "POST", idempotencyKey: newIdempotencyKey() }),
      );
      closePaymentWindow();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not cancel the order.");
      void load();
    } finally {
      setBusy(false);
    }
  }

  if (error && !order) return <Alert tone="error">{error}</Alert>;
  if (!order) return <Spinner />;

  const g = order.gst;
  const cancellable = order.status === "pending_payment" || order.status === "confirmed";
  const payment = order.payment;
  const row = "flex justify-between py-1";

  return (
    <>
      <Link href="/orders" className="btn-text mb-2 -ml-2 text-sm">
        ← All orders
      </Link>
      <div className="mb-4 flex flex-wrap items-center gap-3">
        <h1 className="h1">{order.number}</h1>
        <OrderStatusBadge status={order.status} />
      </div>
      <p className="mb-4 text-sm text-fg-tertiary">Placed {formatDateTime(order.created_at)}</p>

      <div className="mb-4 space-y-3">
        {justPlaced && order.status === "confirmed" && (
          <Alert tone="ok">Order placed! Pay {formatINR(order.total.amount)} in cash when it arrives.</Alert>
        )}
        {order.status === "paid" && <Alert tone="ok">Payment received. Your order is confirmed.</Alert>}
        {pending && (
          <Alert tone="warning">
            Awaiting payment. Complete it in the payment window
            {order.payment_expires_at && ` by ${formatDateTime(order.payment_expires_at)}`}, or the order is
            cancelled and the items released. This page updates automatically.
          </Alert>
        )}
        {order.status === "cancelled" && order.cancellation_reason && (
          <Alert tone="neutral">{CANCEL_REASON[order.cancellation_reason]}</Alert>
        )}
        {order.refund_due && (
          <Alert tone="info">A payment was received for this cancelled order. It will be refunded.</Alert>
        )}
        {(payError || error) && <Alert tone="error">{payError ?? error}</Alert>}
      </div>

      <div className="mb-6 flex flex-wrap gap-3">
        {pending && (
          <button type="button" className="btn-primary" onClick={payNow}>
            Pay now · {formatINR(order.total.amount)}
          </button>
        )}
        {cancellable && (
          <button type="button" className="btn-secondary" disabled={busy} onClick={cancel}>
            {busy ? "Cancelling…" : "Cancel order"}
          </button>
        )}
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
        <section className="card divide-y divide-line">
          {order.items.map((i) => (
            <div key={i.variant_id} className="tabular flex justify-between gap-4 p-4 text-sm">
              <div>
                <p className="font-semibold">{i.title}</p>
                <p className="text-fg-secondary">
                  {formatINR(i.unit_price.amount)} × {i.quantity} · GST {formatRate(i.gst_rate_bps)}
                  {i.hsn_code && ` · HSN ${i.hsn_code}`}
                </p>
              </div>
              <span className="font-semibold">{formatINR(i.line_total.amount)}</span>
            </div>
          ))}
        </section>

        <aside className="space-y-3">
          <div className="card p-4">
            <dl className="tabular text-sm">
              <div className={row}>
                <dt>Subtotal</dt>
                <dd>{formatINR(order.subtotal.amount)}</dd>
              </div>
              <div className={row}>
                <dt>Delivery</dt>
                <dd>{order.delivery_charge.amount ? formatINR(order.delivery_charge.amount) : "FREE"}</dd>
              </div>
              <div className={`${row} border-t border-line pt-2 text-base font-bold`}>
                <dt>Total</dt>
                <dd>{formatINR(order.total.amount)}</dd>
              </div>
              <div className={`${row} text-fg-tertiary`}>
                <dt>Includes GST</dt>
                <dd>{formatINR(g.total.amount)}</dd>
              </div>
              {g.supply_type === "intra_state" ? (
                <>
                  <div className={`${row} pl-3 text-fg-tertiary`}>
                    <dt>CGST</dt>
                    <dd>{formatINR(g.cgst.amount)}</dd>
                  </div>
                  <div className={`${row} pl-3 text-fg-tertiary`}>
                    <dt>SGST</dt>
                    <dd>{formatINR(g.sgst.amount)}</dd>
                  </div>
                </>
              ) : (
                <div className={`${row} pl-3 text-fg-tertiary`}>
                  <dt>IGST</dt>
                  <dd>{formatINR(g.igst.amount)}</dd>
                </div>
              )}
            </dl>
          </div>
          <div className="card space-y-2 p-4 text-sm">
            <h2 className="font-semibold">Payment</h2>
            <p>{order.payment_method === "cod" ? "Cash on Delivery" : "Online"}</p>
            {payment ? (
              <Badge tone={(PAYMENT_STATUS[payment.status] ?? ["neutral", payment.status])[0]}>
                {(PAYMENT_STATUS[payment.status] ?? ["neutral", payment.status])[1]}
              </Badge>
            ) : (
              <Badge tone="warning">Not started</Badge>
            )}
          </div>
          <div className="card space-y-2 p-4">
            <h2 className="text-sm font-semibold">Delivery address</h2>
            <AddressText a={order.shipping_address} />
          </div>
        </aside>
      </div>
    </>
  );
}
