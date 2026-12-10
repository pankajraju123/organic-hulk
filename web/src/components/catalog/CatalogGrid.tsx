"use client";
import { useState } from "react";
import { api } from "@/lib/client/api";
import type { ProductList, ProductListItem } from "@/lib/types";
import { Alert } from "../ui";
import { ProductCard } from "./ProductCard";

/** Server-rendered first page + client "Load more" (keyset cursor, same filters). */
export function CatalogGrid({
  initial,
  initialCursor,
  query,
}: {
  initial: ProductListItem[];
  initialCursor: string | null;
  query: string; // URLSearchParams without cursor
}) {
  const [items, setItems] = useState(initial);
  const [cursor, setCursor] = useState(initialCursor);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);

  async function loadMore() {
    if (!cursor) return;
    setBusy(true);
    setError(false);
    try {
      const page = await api<ProductList>(`/products?${query}&cursor=${encodeURIComponent(cursor)}`);
      setItems((prev) => [...prev, ...page.data]);
      setCursor(page.next_cursor);
    } catch {
      setError(true);
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <ul className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4 lg:gap-6">
        {items.map((item, i) => (
          <li key={item.id}>
            <ProductCard item={item} priority={i < 4} />
          </li>
        ))}
      </ul>
      {error && (
        <div className="mt-6">
          <Alert tone="error">Could not load more products. Try again.</Alert>
        </div>
      )}
      {cursor && (
        <div className="mt-10 text-center">
          <button type="button" className="btn-secondary min-w-48" disabled={busy} onClick={loadMore}>
            {busy ? "Loading…" : "Load more products"}
          </button>
        </div>
      )}
    </>
  );
}
