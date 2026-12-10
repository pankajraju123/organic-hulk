import { ArrowRight, LayoutGrid } from "lucide-react";
import Link from "next/link";
import { CategoryIcon, catalogHref } from "@/lib/catalog-ui";
import { getCategories } from "@/lib/server/catalog";

export async function CategoryStrip() {
  let categories;
  try {
    categories = (await getCategories()).data;
  } catch {
    return null;
  }
  const total = categories.reduce((n, c) => n + c.product_count, 0);
  const card =
    "group flex min-w-40 shrink-0 snap-start flex-col justify-between gap-6 rounded-2xl border border-line bg-surface p-4 transition-[border-color,box-shadow] duration-200 hover:border-line-strong hover:shadow-e1 md:min-w-0";
  return (
    <section id="categories" className="container-page scroll-mt-24 py-12 md:py-16">
      <div className="mb-6 flex items-end justify-between gap-4">
        <div>
          <p className="eyebrow text-accent-ink">Shop by category</p>
          <h2 className="h2 mt-2">What are you stocking up on?</h2>
        </div>
      </div>
      <ul className="-mx-4 flex snap-x gap-3 overflow-x-auto px-4 pb-2 md:mx-0 md:grid md:grid-cols-4 md:overflow-visible md:px-0 lg:grid-cols-7">
        {categories.map((c) => (
            <li key={c.slug} className="contents">
              <Link href={catalogHref({ category: c.slug, sort: "featured" })} className={card}>
                <span className="flex size-11 items-center justify-center rounded-full bg-raised text-primary transition-colors duration-200 group-hover:bg-primary group-hover:text-on-primary">
                  <CategoryIcon slug={c.slug} className="size-5" strokeWidth={1.6} />
                </span>
                <span>
                  <span className="block font-semibold leading-5">{c.name}</span>
                  <span className="tabular mt-1 block text-xs text-fg-secondary">
                    {c.product_count} {c.product_count === 1 ? "item" : "items"}
                  </span>
                </span>
              </Link>
            </li>
        ))}
        <li className="contents">
          <Link href="/#catalog" className={`${card} border-primary/30 bg-ok-bg`}>
            <span className="flex size-11 items-center justify-center rounded-full bg-primary text-on-primary">
              <LayoutGrid aria-hidden className="size-5" strokeWidth={1.6} />
            </span>
            <span>
              <span className="flex items-center gap-1 font-semibold leading-5">
                Everything <ArrowRight aria-hidden className="size-4 transition-transform duration-200 group-hover:translate-x-0.5" />
              </span>
              <span className="tabular mt-1 block text-xs text-fg-secondary">{total} items</span>
            </span>
          </Link>
        </li>
      </ul>
    </section>
  );
}
