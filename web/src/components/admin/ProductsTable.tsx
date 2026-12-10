"use client";
import { Plus, Search } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api, ApiError } from "@/lib/client/api";
import { formatDateTime, formatINR } from "@/lib/money";
import type { AdminProductList, AdminProductSummary, ProductStatus } from "@/lib/types";
import { Alert, Badge, Spinner, type Tone } from "../ui";

const STATUS_TONE: Record<ProductStatus, [Tone, string]> = {
  active: ["ok", "Active"],
  draft: ["warning", "Draft"],
  archived: ["neutral", "Archived"],
};

export function ProductStatusBadge({ status }: { status: ProductStatus }) {
  const [tone, label] = STATUS_TONE[status];
  return <Badge tone={tone}>{label}</Badge>;
}

export function ProductsTable({ initialStatus = "" }: { initialStatus?: "" | ProductStatus }) {
  const [q, setQ] = useState("");
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState<"" | ProductStatus>(initialStatus);
  const [rows, setRows] = useState<AdminProductSummary[] | null>(null);
  const [cursor, setCursor] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const path = (after: string | null) => {
    const qs = new URLSearchParams({ limit: "50" });
    if (query) qs.set("q", query);
    if (status) qs.set("status", status);
    if (after) qs.set("cursor", after);
    return `/admin/products?${qs}`;
  };

  useEffect(() => {
    let active = true;
    api<AdminProductList>(path(null)).then(
      (page) => {
        if (!active) return;
        setRows(page.data);
        setCursor(page.next_cursor);
        setError(null);
      },
      (e) => active && setError(e instanceof ApiError ? e.message : "Could not load products."),
    );
    return () => {
      active = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps -- path() only depends on these
  }, [query, status]);

  async function loadMore() {
    if (!cursor) return;
    setBusy(true);
    try {
      const page = await api<AdminProductList>(path(cursor));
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
      <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="h1">Products & stock</h1>
          <p className="mt-1 text-sm text-fg-secondary">All products, including drafts and archived ones.</p>
        </div>
        <Link href="/admin/products/new" className="btn-primary">
          <Plus aria-hidden className="size-4" /> New product
        </Link>
      </div>
      <form
        className="mb-4 flex flex-wrap gap-3"
        onSubmit={(e) => {
          e.preventDefault();
          setQuery(q.trim());
        }}
      >
        <div className="relative min-w-60 flex-1">
          <Search aria-hidden className="pointer-events-none absolute top-1/2 left-3.5 size-4 -translate-y-1/2 text-fg-tertiary" />
          <label htmlFor="ap-q" className="sr-only">Search products</label>
          <input id="ap-q" type="search" className="input pl-10" placeholder="Search title or slug" value={q} onChange={(e) => setQ(e.target.value)} />
        </div>
        <label className="sr-only" htmlFor="ap-status">Status</label>
        <select id="ap-status" className="input w-auto" value={status} onChange={(e) => setStatus(e.target.value as "" | ProductStatus)}>
          <option value="">All statuses</option>
          <option value="active">Active</option>
          <option value="draft">Draft</option>
          <option value="archived">Archived</option>
        </select>
        <button className="btn-secondary">Search</button>
      </form>
      {error && <Alert tone="error">{error}</Alert>}
      {!rows ? (
        <Spinner />
      ) : rows.length === 0 ? (
        <Alert tone="info">No products match.</Alert>
      ) : (
        <div className="card overflow-x-auto">
          <table className="w-full min-w-[640px] text-sm">
            <thead className="border-b border-line text-left text-xs text-fg-tertiary">
              <tr>
                <th scope="col" className="px-4 py-3 font-medium">Product</th>
                <th scope="col" className="px-4 py-3 font-medium">Status</th>
                <th scope="col" className="px-4 py-3 text-right font-medium">From</th>
                <th scope="col" className="px-4 py-3 text-right font-medium">Pack sizes</th>
                <th scope="col" className="px-4 py-3 text-right font-medium">Available</th>
                <th scope="col" className="px-4 py-3 font-medium">Updated</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {rows.map((p) => (
                <tr key={p.id} className="hover:bg-raised">
                  <td className="px-4 py-3">
                    <Link href={`/admin/products/${p.id}`} className="font-semibold text-link hover:underline">
                      {p.title}
                    </Link>
                    <p className="text-xs text-fg-tertiary">{p.category?.name ?? "No category"} · {p.slug}</p>
                  </td>
                  <td className="px-4 py-3"><ProductStatusBadge status={p.status} /></td>
                  <td className="tabular px-4 py-3 text-right">{p.min_price ? formatINR(p.min_price.amount) : "–"}</td>
                  <td className="tabular px-4 py-3 text-right">{p.variant_count}</td>
                  <td className={`tabular px-4 py-3 text-right ${p.available === 0 ? "font-semibold text-error" : p.available <= 5 ? "font-semibold text-accent-ink" : ""}`}>
                    {p.available}
                  </td>
                  <td className="px-4 py-3 text-xs text-fg-secondary">{formatDateTime(p.updated_at)}</td>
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
