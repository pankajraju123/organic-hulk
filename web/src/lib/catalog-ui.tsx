// Presentation helpers shared by catalog components (icons, labels, sort options).
import { createElement } from "react";
import {
  CookingPot,
  Droplets,
  Hexagon,
  Leaf,
  type LucideIcon,
  type LucideProps,
  Shirt,
  Sparkles,
  Wheat,
} from "lucide-react";
import type { Badge, Sort } from "@/lib/types";

const CATEGORY_ICONS: Record<string, LucideIcon> = {
  "grains-rice": Wheat,
  "oils-ghee": Droplets,
  "honey-sweeteners": Hexagon,
  handloom: Shirt,
  "personal-care": Sparkles,
  "kitchen-home": CookingPot,
};

export function categoryIcon(slug: string | null | undefined): LucideIcon {
  return (slug && CATEGORY_ICONS[slug]) || Leaf;
}

/** The category's icon as an element (a lookup, not a component created per render). */
export function CategoryIcon({ slug, ...props }: { slug: string | null | undefined } & LucideProps) {
  return createElement(categoryIcon(slug), { "aria-hidden": true, ...props });
}

export const BADGE_LABEL: Record<Badge, string> = {
  organic: "Organic",
  best_seller: "Best seller",
  bulk_save: "Bulk save",
  new_arrival: "New",
};

export const SORT_OPTIONS: { value: Sort; label: string }[] = [
  { value: "featured", label: "Featured" },
  { value: "newest", label: "Newest" },
  { value: "price_asc", label: "Price: Low to High" },
  { value: "price_desc", label: "Price: High to Low" },
];

export const LOW_STOCK = 5;

export type CatalogFilters = { category?: string; sort: Sort; q?: string };

/** Homepage catalog URL for a set of filters (default sort "featured" is implicit). */
export function catalogHref(f: CatalogFilters): string {
  const qs = new URLSearchParams();
  if (f.category) qs.set("category", f.category);
  if (f.sort !== "featured") qs.set("sort", f.sort);
  if (f.q) qs.set("q", f.q);
  const s = qs.toString();
  return `/${s ? `?${s}` : ""}#catalog`;
}
