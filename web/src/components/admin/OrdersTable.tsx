"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api, ApiError } from "@/lib/client/api";
import { formatDateTime, formatINR } from "@/lib/money";
import type { AdminOrderList, AdminOrderSummary, OrderStatus } from "@/lib/types";
import { Alert, OrderStatusBadge, Spinner } from "../ui";

export const ORDER_FILTERS: { value: "" | OrderStatus; label: string }[] = [
  { value: "", label: "All" },
  { value: "confirmed", label: "COD to deliver" },
  { value: "paid", label: "Paid to deliver" },
  { value: "pending_payment", label: "Awaiting payment" },
  { value: "fulfilled", label: "Delivered" },
  { value: "cancelled", label: "Cancelled" },
];

export function OrdersTable({ initialStatus = "" }: { initialStatus?: "" | OrderStatus }) {
  const [status, setStatus] = useState<"" | OrderStatus>(initialStatus);
  const [rows, setRows] = useState<AdminOrderSummary[] | null>(null);
  const [cursor, setCursor] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const path = (after: string | null) => {
    const qs = new URLSearchParams({ limit: "50" });
    if (status) qs.set("status", status);
    if (after) qs.set("cursor", after);
    return `/admin/orders?${qs}`;
  };

  useEffect(() => {
    let active = true;
    api<AdminOrderList>(path(null)).then(
      (page) => {
        if (!active) return;
        setRows(page.data);
        setCursor(page.next_cursor);
        setError(null);
      },
      (e) => active && setError(e instanceof ApiError ? e.message : "Could not load orders."),
    );
    return () => {
      active = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps -- path() only depends on status
  }, [status]);

  async function loadMore() {
    if (!cursor) return;
    setBusy(true);
    try {
      const page = await api<AdminOrderList>(path(cursor));
      setRows((r) => [...(r ?? []), ...page.data]);
      setCursor(page.next_cursor);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not load more.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <h1 className="h1 mb-6">Orders</h1>
      <nav aria-label="Filter orders" className="mb-4 flex gap-2 overflow-x-auto pb-1">
        {ORDER_FILTERS.map((f) => (
          <button
            key={f.value}
            type="button"
            aria-pressed={status === f.value}
            onClick={() => {
              setRows(null);
              setStatus(f.value);
            }}
            className={`flex min-h-10 shrink-0 items-center rounded-full border px-4 text-sm font-medium transition-colors duration-150 ${
              status === f.value ? "border-primary bg-primary text-on-primary" : "border-line bg-raised text-fg-secondary hover:text-fg"
            }`}
          >
            {f.label}
          </button>
        ))}
      </nav>
      {error && <Alert tone="error">{error}</Alert>}
      {!rows ? (
        <Spinner />
      ) : rows.length === 0 ? (
        <Alert tone="info">No orders here.</Alert>
      ) : (
        <div className="card overflow-x-auto">
          <table className="w-full min-w-[720px] text-sm">
            <thead className="border-b border-line text-left text-xs text-fg-tertiary">
              <tr>
                <th scope="col" className="px-4 py-3 font-medium">Order</th>
                <th scope="col" className="px-4 py-3 font-medium">Customer</th>
                <th scope="col" className="px-4 py-3 font-medium">Status</th>
                <th scope="col" className="px-4 py-3 font-medium">Payment</th>
                <th scope="col" className="px-4 py-3 text-right font-medium">Items</th>
                <th scope="col" className="px-4 py-3 text-right font-medium">Total</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {rows.map((o) => (
                <tr key={o.id} className="hover:bg-raised">
                  <td className="px-4 py-3">
                    <Link href={`/admin/orders/${o.id}`} className="font-semibold text-link hover:underline">
                      {o.number}
                    </Link>
                    <p className="text-xs text-fg-tertiary">{formatDateTime(o.created_at)}</p>
                  </td>
                  <td className="max-w-48 truncate px-4 py-3">{o.customer_email ?? "–"}</td>
                  <td className="px-4 py-3"><OrderStatusBadge status={o.status as OrderStatus} /></td>
                  <td className="px-4 py-3 text-xs">
                    {o.payment_method === "cod" ? "COD" : "Online"}
                    {o.payment_status && <span className="block text-fg-tertiary">{o.payment_status.replace("_", " ")}</span>}
                  </td>
                  <td className="tabular px-4 py-3 text-right">{o.item_count}</td>
                  <td className="tabular px-4 py-3 text-right font-semibold">{formatINR(o.total.amount)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {cursor && (
        <div className="mt-6 text-center">
          <button type="button" className="btn-secondary" disabled={busy} onClick={loadMore}>
            {busy ? "Loading…" : "Load more"}
          </button>
        </div>
      )}
    </>
  );
}
