import { ArrowRight, HandCoins, Receipt, Truck } from "lucide-react";
import Link from "next/link";
import { Suspense } from "react";
import { formatINR } from "@/lib/money";
import { getProducts } from "@/lib/server/catalog";
import { ProductBadge, ProductImage } from "../ui";
import { Botanical } from "./Botanical";

const TRUST = [
  { icon: Truck, title: "Free delivery", text: "on orders over ₹499" },
  { icon: HandCoins, title: "Cash on Delivery", text: "up to ₹2,000" },
  { icon: Receipt, title: "GST included", text: "in every price" },
];

async function Showcase() {
  let product;
  try {
    product = (await getProducts({ sort: "featured", limit: 1 })).data[0];
  } catch {
    product = undefined;
  }
  if (!product) return <ShowcaseFrame />;
  return (
    <ShowcaseFrame>
      <Link href={`/products/${product.slug}`} className="group block w-[78%] max-w-sm rounded-2xl border border-line bg-raised p-3 shadow-e2 transition-shadow duration-200 hover:shadow-e3">
        <ProductImage image={product.image} title={product.title} categorySlug={product.category?.slug} sizes="(min-width: 1024px) 24rem, 70vw" zoom priority />
        <div className="flex items-start justify-between gap-3 px-1 pt-3">
          <div>
            <p className="eyebrow text-[11px] text-fg-secondary">{product.category?.name}</p>
            <p className="mt-1 font-semibold">{product.title}</p>
          </div>
          {product.badges[0] && <ProductBadge badge={product.badges[0]} />}
        </div>
      </Link>
      <div className="absolute bottom-6 left-4 rounded-2xl border border-line bg-raised px-4 py-3 shadow-e2 sm:bottom-10 sm:left-0 sm:-translate-x-1/4">
        <p className="eyebrow text-[11px] text-fg-tertiary">Featured</p>
        <p className="tabular mt-0.5 text-lg font-bold">
          From {formatINR(product.min_price.amount)}
          <span className="ml-1 text-sm font-normal text-fg-secondary">/ {product.unit_label}</span>
        </p>
      </div>
    </ShowcaseFrame>
  );
}

function ShowcaseFrame({ children }: { children?: React.ReactNode }) {
  return (
    <div className="relative flex aspect-[5/6] items-center justify-center rounded-3xl border border-line bg-surface sm:aspect-square lg:aspect-[5/6]">
      <Botanical className="absolute inset-0 size-full p-6 text-primary/25" />
      {children}
    </div>
  );
}

export function Hero() {
  return (
    <section className="container-page grid items-center gap-12 py-12 md:py-20 lg:grid-cols-[1.1fr_1fr] lg:gap-16">
      <div>
        <p className="eyebrow inline-flex items-center gap-2 rounded-full border border-line bg-surface px-3 py-1.5 text-accent-ink">
          <span aria-hidden className="size-1.5 rounded-full bg-accent" />
          Small-batch · from Indian farms
        </p>
        <h1 className="display mt-6 text-[2.375rem] leading-[1.1] text-fg sm:text-5xl md:text-[3.5rem] md:leading-[1.05]">
          Honest food, grown slowly and sold simply.
        </h1>
        <p className="mt-6 max-w-xl text-lg leading-7 text-fg-secondary">
          Unpolished grains, cold-pressed oils, raw honey and handwoven cotton, sourced from small
          producers and priced with GST already included.
        </p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link href="/#catalog" className="btn-primary min-h-12 px-6">
            Shop the catalog <ArrowRight aria-hidden className="size-4" />
          </Link>
          <Link href="/#categories" className="btn-secondary min-h-12 px-6">
            Browse by category
          </Link>
        </div>
        <ul className="mt-10 grid max-w-xl grid-cols-3 divide-x divide-line border-t border-line pt-6">
          {TRUST.map(({ icon: Icon, title, text }) => (
            <li key={title} className="px-3 first:pl-0">
              <Icon aria-hidden className="size-5 text-primary" />
              <p className="mt-2 text-sm font-semibold">{title}</p>
              <p className="text-xs text-fg-secondary">{text}</p>
            </li>
          ))}
        </ul>
      </div>
      <Suspense fallback={<ShowcaseFrame />}>
        <Showcase />
      </Suspense>
    </section>
  );
}
