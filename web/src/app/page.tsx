import Link from "next/link";
import { Suspense } from "react";
import { Alert, Badge, ProductTile, Spinner } from "@/components/ui";
import { formatINR } from "@/lib/money";
import { getProducts } from "@/lib/server/catalog";

async function ProductGrid({ searchParams }: { searchParams: PageProps<"/">["searchParams"] }) {
  const cursor = (await searchParams).cursor;
  let page;
  try {
    page = await getProducts(typeof cursor === "string" ? cursor : undefined);
  } catch {
    return (
      <Alert tone="error">
        Can&apos;t load products. Is the API running on 127.0.0.1:8000?
      </Alert>
    );
  }
  if (page.data.length === 0) {
    return (
      <Alert tone="info">
        No products yet. Seed the catalog: <code>cd backend &amp;&amp; .venv/bin/python -m app.seed</code>
      </Alert>
    );
  }
  return (
    <>
      <ul className="grid grid-cols-2 gap-3 min-[600px]:grid-cols-3 md:gap-4 lg:grid-cols-4 xl:grid-cols-5">
        {page.data.map((p) => (
          <li key={p.id}>
            <Link href={`/products/${p.slug}`} className="card block h-full p-3 hover:shadow-e2">
              <ProductTile title={p.title} />
              <h2 className="mt-3 text-sm leading-5 text-fg">{p.title}</h2>
              <p className="tabular mt-1 font-bold text-price">
                {formatINR(p.min_price.amount)}
                {p.max_price.amount !== p.min_price.amount && ` – ${formatINR(p.max_price.amount)}`}
              </p>
              <div className="mt-2">
                {p.in_stock ? <Badge tone="ok">In stock</Badge> : <Badge tone="error">Out of stock</Badge>}
              </div>
            </Link>
          </li>
        ))}
      </ul>
      {page.next_cursor && (
        <div className="mt-6 text-center">
          <Link className="btn-secondary" href={`/?cursor=${encodeURIComponent(page.next_cursor)}`}>
            More products
          </Link>
        </div>
      )}
    </>
  );
}

export default function Home({ searchParams }: PageProps<"/">) {
  return (
    <>
      <h1 className="h1 mb-1">Products</h1>
      <p className="mb-6 text-sm text-fg-secondary">
        Prices are inclusive of all taxes. Free delivery on orders of ₹499 or more.
      </p>
      <Suspense fallback={<Spinner label="Loading products…" />}>
        <ProductGrid searchParams={searchParams} />
      </Suspense>
    </>
  );
}
