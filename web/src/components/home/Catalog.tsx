import { CatalogGrid } from "../catalog/CatalogGrid";
import { FilterBar } from "../catalog/FilterBar";
import { Alert } from "../ui";
import { type CatalogFilters, SORT_OPTIONS } from "@/lib/catalog-ui";
import { getCategories, getProducts, productQueryString } from "@/lib/server/catalog";
import type { Sort } from "@/lib/types";

const SLUG = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const PAGE = 12;

function one(value: string | string[] | undefined): string | undefined {
  return typeof value === "string" ? value : undefined;
}

/** Parse untrusted query params into valid filters (bad values fall back to defaults). */
export function parseFilters(params: Record<string, string | string[] | undefined>): CatalogFilters {
  const sort = one(params.sort);
  const category = one(params.category);
  const q = one(params.q)?.trim().slice(0, 100);
  return {
    sort: SORT_OPTIONS.some((o) => o.value === sort) ? (sort as Sort) : "featured",
    category: category && SLUG.test(category) ? category : undefined,
    q: q || undefined,
  };
}

export async function Catalog({ searchParams }: { searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  const filters = parseFilters(await searchParams);
  const query = productQueryString({ ...filters, limit: PAGE });
  let page, categories;
  try {
    [page, categories] = await Promise.all([getProducts({ ...filters, limit: PAGE }), getCategories()]);
  } catch {
    return (
      <Alert tone="error">Can&apos;t load products. Is the API running on 127.0.0.1:8000?</Alert>
    );
  }
  return (
    <>
      <FilterBar categories={categories.data} filters={filters} />
      <div className="mt-8">
        {page.data.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-line-strong p-12 text-center">
            <p className="display text-2xl">Nothing matches that yet</p>
            <p className="mt-2 text-fg-secondary">
              Try another word or category. New products are added regularly.
            </p>
          </div>
        ) : (
          <CatalogGrid key={query} initial={page.data} initialCursor={page.next_cursor} query={query} />
        )}
      </div>
    </>
  );
}
