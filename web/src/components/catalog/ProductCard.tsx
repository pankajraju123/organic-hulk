"use client";
import { Eye } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { LOW_STOCK } from "@/lib/catalog-ui";
import type { ProductListItem } from "@/lib/types";
import { LowStockPill, Price, ProductBadge, ProductImage } from "../ui";
import { AddToCart } from "./AddToCart";
import { QuickView } from "./QuickView";

export function ProductCard({ item, priority = false }: { item: ProductListItem; priority?: boolean }) {
  const [quickView, setQuickView] = useState(false);
  const v = item.default_variant;
  const href = `/products/${item.slug}`;
  const badge = item.badges[0];

  return (
    <article className="group relative flex h-full flex-col rounded-2xl border border-line bg-surface p-3 transition-shadow duration-200 hover:shadow-e2">
      <div className="relative">
        <Link href={href} tabIndex={-1} aria-hidden>
          <ProductImage
            image={item.image}
            title={item.title}
            categorySlug={item.category?.slug}
            sizes="(min-width: 1024px) 25vw, (min-width: 640px) 50vw, 100vw"
            zoom
            priority={priority}
          />
        </Link>
        {badge && (
          <div className="absolute top-3 left-3">
            <ProductBadge badge={badge} />
          </div>
        )}
        <button
          type="button"
          onClick={() => setQuickView(true)}
          className="absolute top-3 right-3 z-10 flex size-9 items-center justify-center rounded-full border border-line bg-raised/90 text-fg opacity-100 shadow-e1 backdrop-blur transition-opacity duration-150 hover:bg-raised md:opacity-0 md:group-focus-within:opacity-100 md:group-hover:opacity-100"
          aria-label={`Quick view: ${item.title}`}
        >
          <Eye aria-hidden className="size-4" />
        </button>
      </div>

      <div className="flex flex-1 flex-col px-1 pt-4">
        <div className="flex flex-wrap items-center gap-2 text-xs text-fg-secondary">
          {item.category && <span className="eyebrow text-[11px]">{item.category.name}</span>}
          <span className="tabular rounded-full border border-line bg-raised px-2 py-0.5 font-medium text-fg">
            {v.name}
            {item.variant_count > 1 && ` · +${item.variant_count - 1}`}
          </span>
        </div>
        <h3 className="mt-2 text-base leading-6 font-semibold text-fg">
          <Link href={href} className="after:absolute after:inset-0 after:content-[''] focus-visible:outline-none">
            {item.title}
          </Link>
        </h3>
        {item.short_note && (
          <p className="mt-1 line-clamp-1 text-sm text-fg-secondary">{item.short_note}</p>
        )}
        <div className="mt-auto flex flex-wrap items-end justify-between gap-3 pt-4">
          <div>
            <Price money={v.price} unit={item.unit_label} />
            {v.in_stock && v.available_quantity <= LOW_STOCK && (
              <div className="mt-1">
                <LowStockPill count={v.available_quantity} />
              </div>
            )}
          </div>
          {/* above the card-wide link overlay */}
          <div className="relative z-10">
            <AddToCart variantId={v.id} available={v.available_quantity} title={item.title} />
          </div>
        </div>
      </div>
      {quickView && <QuickView slug={item.slug} onClose={() => setQuickView(false)} />}
    </article>
  );
}
