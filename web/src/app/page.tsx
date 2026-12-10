import { Suspense } from "react";
import { Catalog } from "@/components/home/Catalog";
import { CategoryStrip } from "@/components/home/CategoryStrip";
import { Hero } from "@/components/home/Hero";
import { BulkBanner, TrustStrip } from "@/components/home/TrustAndBulk";
import { Spinner } from "@/components/ui";

export default function Home({ searchParams }: PageProps<"/">) {
  return (
    <>
      <Hero />
      <Suspense fallback={<div className="h-48" />}>
        <CategoryStrip />
      </Suspense>
      <section id="catalog" aria-labelledby="catalog-title" className="container-page scroll-mt-20 py-12 md:py-16">
        <div className="mb-6">
          <p className="eyebrow text-accent-ink">The pantry</p>
          <h2 id="catalog-title" className="h2 mt-2">
            Everything in stock
          </h2>
        </div>
        <Suspense fallback={<Spinner label="Loading products…" />}>
          <Catalog searchParams={searchParams} />
        </Suspense>
      </section>
      <TrustStrip />
      <BulkBanner />
    </>
  );
}
