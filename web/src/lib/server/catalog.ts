// Public catalog reads, rendered on the server (no session needed).
import type {
  CategoryList,
  ProductDetail,
  ProductList,
  RelatedProducts,
  Sort,
} from "@/lib/types";
import { API_V1 } from "./config";

export type ProductQuery = {
  sort?: Sort;
  category?: string;
  q?: string;
  cursor?: string;
  limit?: number;
};

export function productQueryString({ sort, category, q, cursor, limit = 12 }: ProductQuery): string {
  const qs = new URLSearchParams({ limit: String(limit) });
  if (sort) qs.set("sort", sort);
  if (category) qs.set("category", category);
  if (q) qs.set("q", q);
  if (cursor) qs.set("cursor", cursor);
  return qs.toString();
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${API_V1}${path}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Catalog request failed (${res.status}): ${path}`);
  return res.json();
}

export function getProducts(query: ProductQuery = {}): Promise<ProductList> {
  return get(`/products?${productQueryString(query)}`);
}

export function getCategories(): Promise<CategoryList> {
  return get("/categories");
}

export async function getProduct(slug: string): Promise<ProductDetail | null> {
  const res = await fetch(`${API_V1}/products/${encodeURIComponent(slug)}`, { cache: "no-store" });
  if (res.status === 404 || res.status === 422) return null;
  if (!res.ok) throw new Error(`Product request failed (${res.status})`);
  return res.json();
}

export function getRelated(slug: string, limit = 4): Promise<RelatedProducts> {
  return get(`/products/${encodeURIComponent(slug)}/related?limit=${limit}`);
}
