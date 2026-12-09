import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";
import { ProductView } from "@/components/ProductView";
import { Spinner } from "@/components/ui";
import { getProduct } from "@/lib/server/catalog";

async function Product({ params }: { params: PageProps<"/products/[slug]">["params"] }) {
  const { slug } = await params;
  const product = await getProduct(slug);
  if (!product) notFound();
  return <ProductView product={product} />;
}

export default function ProductPage({ params }: PageProps<"/products/[slug]">) {
  return (
    <>
      <Link href="/" className="btn-text mb-2 -ml-2 text-sm">
        ← All products
      </Link>
      <Suspense fallback={<Spinner />}>
        <Product params={params} />
      </Suspense>
    </>
  );
}
