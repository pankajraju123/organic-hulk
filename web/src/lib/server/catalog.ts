// Public catalog reads, rendered on the server (no session needed).
import type { ProductDetail, ProductList } from "@/lib/types";
import { API_V1 } from "./config";

export async function getProducts(cursor?: string): Promise<ProductList> {
  const qs = new URLSearchParams({ limit: "20" });
  if (cursor) qs.set("cursor", cursor);
  const res = await fetch(`${API_V1}/products?${qs}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Catalog request failed (${res.status})`);
  return res.json();
}

export async function getProduct(slug: string): Promise<ProductDetail | null> {
  const res = await fetch(`${API_V1}/products/${encodeURIComponent(slug)}`, { cache: "no-store" });
  if (res.status === 404 || res.status === 422) return null;
  if (!res.ok) throw new Error(`Product request failed (${res.status})`);
  return res.json();
}
