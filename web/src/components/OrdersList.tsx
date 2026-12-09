"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api, ApiError } from "@/lib/client/api";
import { formatDateTime, formatINR } from "@/lib/money";
import type { OrderList, OrderSummaryOut } from "@/lib/types";
import { Alert, OrderStatusBadge, Spinner } from "./ui";

export function OrdersList() {
  const [orders, setOrders] = useState<OrderSummaryOut[] | null>(null);
  const [cursor, setCursor] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchPage = (after: string | null) =>
    api<OrderList>(`/orders?limit=20${after ? `&cursor=${encodeURIComponent(after)}` : ""}`);
  const fail = (e: unknown) =>
    setError(e instanceof ApiError ? e.message : "Could not load your orders.");

  async function loadMore(after: string) {
    setBusy(true);
    try {
      const page = await fetchPage(after);
      setOrders((prev) => [...(prev ?? []), ...page.data]);
      setCursor(page.next_cursor);
    } catch (e) {
      fail(e);
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    fetchPage(null).then((page) => {
      setOrders(page.data);
      setCursor(page.next_cursor);
    }, fail);
  }, []);

  if (error) return <Alert tone="error">{error}</Alert>;
  if (!orders) return <Spinner />;
  if (orders.length === 0) {
    return (
      <div className="py-12 text-center">
        <h1 className="text-3xl leading-10 font-bold">No orders yet</h1>
        <Link href="/" className="btn-primary mt-6">
          Start shopping
        </Link>
      </div>
    );
  }
  return (
    <>
      <h1 className="h1 mb-4">Orders</h1>
      <ul className="space-y-3">
        {orders.map((o) => (
          <li key={o.id}>
            <Link href={`/orders/${o.id}`} className="card flex flex-wrap items-center gap-x-6 gap-y-2 p-4 hover:shadow-e2">
              <div className="min-w-0 flex-1">
                <p className="font-semibold">{o.number}</p>
                <p className="truncate text-sm text-fg-secondary">
                  {o.first_item_title}
                  {o.item_count > 1 && ` + ${o.item_count - 1} more`}
                </p>
                <p className="text-xs text-fg-tertiary">{formatDateTime(o.created_at)}</p>
              </div>
              <OrderStatusBadge status={o.status} />
              <span className="tabular w-24 text-right font-bold">{formatINR(o.total.amount)}</span>
            </Link>
          </li>
        ))}
      </ul>
      {cursor && (
        <div className="mt-6 text-center">
          <button type="button" className="btn-secondary" disabled={busy} onClick={() => loadMore(cursor)}>
            {busy ? "Loading…" : "Load more"}
          </button>
        </div>
      )}
    </>
  );
}
