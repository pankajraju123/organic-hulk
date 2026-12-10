import { notFound } from "next/navigation";
import { Suspense } from "react";
import { ProductCard } from "@/components/catalog/ProductCard";
import { ProductView } from "@/components/catalog/ProductView";
import { Spinner } from "@/components/ui";
import { getProduct, getRelated } from "@/lib/server/catalog";

async function Related({ slug }: { slug: string }) {
  let items;
  try {
    items = (await getRelated(slug, 4)).data;
  } catch {
    return null;
  }
  if (items.length === 0) return null;
  return (
    <section aria-labelledby="related-title" className="mt-20 border-t border-line pt-12">
      <p className="eyebrow text-accent-ink">Pairs well with</p>
      <h2 id="related-title" className="h2 mt-2">You may also like</h2>
      <ul className="mt-8 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4 lg:gap-6">
        {items.map((item) => (
          <li key={item.id}>
            <ProductCard item={item} />
          </li>
        ))}
      </ul>
    </section>
  );
}

async function Product({ params }: { params: PageProps<"/products/[slug]">["params"] }) {
  const { slug } = await params;
  const product = await getProduct(slug);
  if (!product) notFound();
  return (
    <>
      <ProductView product={product} />
      <Suspense fallback={null}>
        <Related slug={slug} />
      </Suspense>
    </>
  );
}

export default function ProductPage({ params }: PageProps<"/products/[slug]">) {
  return (
    <div className="container-page py-8 md:py-12">
      <Suspense fallback={<Spinner />}>
        <Product params={params} />
      </Suspense>
    </div>
  );
}
