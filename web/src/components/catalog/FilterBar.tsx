"use client";
import { X } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { type CatalogFilters, catalogHref, SORT_OPTIONS } from "@/lib/catalog-ui";
import type { CategoryOut, Sort } from "@/lib/types";

/** Category tabs, sort selector and removable chips for the active filters. */
export function FilterBar({ categories, filters }: { categories: CategoryOut[]; filters: CatalogFilters }) {
  const router = useRouter();
  const tab = (active: boolean) =>
    `flex min-h-10 shrink-0 items-center rounded-full border px-4 text-sm font-medium transition-colors duration-150 ${
      active
        ? "border-primary bg-primary text-on-primary"
        : "border-line bg-raised text-fg-secondary hover:border-line-strong hover:text-fg"
    }`;
  const activeCategory = categories.find((c) => c.slug === filters.category);

  return (
    <div className="sticky top-16 z-20 -mx-4 border-y border-line bg-canvas/95 px-4 py-3 backdrop-blur-md md:mx-0 md:rounded-2xl md:border md:px-4">
      <div className="flex flex-col gap-3 lg:flex-row lg:items-center">
        <nav aria-label="Filter by category" className="-mx-1 flex min-w-0 gap-2 overflow-x-auto px-1 pb-1 lg:flex-1 lg:pb-0">
          <Link href={catalogHref({ ...filters, category: undefined })} className={tab(!filters.category)} aria-current={!filters.category ? "page" : undefined} scroll={false}>
            All
          </Link>
          {categories.map((c) => (
            <Link
              key={c.slug}
              href={catalogHref({ ...filters, category: c.slug })}
              className={tab(filters.category === c.slug)}
              aria-current={filters.category === c.slug ? "page" : undefined}
              scroll={false}
            >
              {c.name}
              <span className="tabular ml-1.5 text-xs opacity-75">{c.product_count}</span>
            </Link>
          ))}
        </nav>
        <label className="flex shrink-0 items-center gap-2 text-sm text-fg-secondary">
          Sort
          <select
            className="input min-h-10 w-auto rounded-full py-0 pr-8 text-sm"
            value={filters.sort}
            onChange={(e) => router.push(catalogHref({ ...filters, sort: e.target.value as Sort }), { scroll: false })}
          >
            {SORT_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </label>
      </div>
      {(activeCategory || filters.q) && (
        <div className="mt-3 flex flex-wrap items-center gap-2 text-sm">
          <span className="text-fg-tertiary">Showing:</span>
          {filters.q && (
            <Link href={catalogHref({ ...filters, q: undefined })} scroll={false} className="inline-flex min-h-8 items-center gap-1.5 rounded-full bg-surface px-3 hover:bg-muted" aria-label={`Remove search “${filters.q}”`}>
              “{filters.q}” <X aria-hidden className="size-3.5" />
            </Link>
          )}
          {activeCategory && (
            <Link href={catalogHref({ ...filters, category: undefined })} scroll={false} className="inline-flex min-h-8 items-center gap-1.5 rounded-full bg-surface px-3 hover:bg-muted" aria-label={`Remove category ${activeCategory.name}`}>
              {activeCategory.name} <X aria-hidden className="size-3.5" />
            </Link>
          )}
          <Link href={catalogHref({ sort: filters.sort })} scroll={false} className="btn-text min-h-8 text-sm">
            Clear all
          </Link>
        </div>
      )}
    </div>
  );
}
