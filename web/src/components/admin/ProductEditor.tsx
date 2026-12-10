"use client";
import { ExternalLink } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { api, ApiError } from "@/lib/client/api";
import type { AdminProduct } from "@/lib/types";
import { Alert, Spinner } from "../ui";
import { ProductForm } from "./ProductForm";
import { ProductStatusBadge } from "./ProductsTable";
import { VariantsEditor } from "./VariantsEditor";

export function ProductEditor({ id }: { id: string }) {
  const [product, setProduct] = useState<AdminProduct | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<AdminProduct>(`/admin/products/${id}`).then(setProduct, (e) =>
      setError(e instanceof ApiError ? e.message : "Could not load the product."),
    );
  }, [id]);

  if (!product) return error ? <Alert tone="error">{error}</Alert> : <Spinner />;
  const live = product.status === "active" && product.variants.some((v) => v.is_active);
  return (
    <div className="space-y-6">
      <div>
        <Link href="/admin/products" className="btn-text -ml-2 text-sm">
          ← All products
        </Link>
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="h1">{product.title}</h1>
          <ProductStatusBadge status={product.status} />
          {live && (
            <a href={`/products/${product.slug}`} target="_blank" rel="noreferrer" className="btn-text text-sm">
              View in shop <ExternalLink aria-hidden className="size-4" />
            </a>
          )}
        </div>
        {!live && (
          <p className="mt-1 text-sm text-fg-secondary">
            Hidden from the shop: it needs status “Active” and at least one pack size for sale.
          </p>
        )}
        <p className="mt-1 text-xs text-fg-tertiary">
          Photos are managed with <code>python -m app.media</code> for now (see backend/README.md).
        </p>
      </div>
      <ProductForm product={product} onSaved={setProduct} />
      <VariantsEditor product={product} onChange={setProduct} />
    </div>
  );
}

export function NewProduct() {
  const router = useRouter();
  return (
    <div className="space-y-6">
      <div>
        <Link href="/admin/products" className="btn-text -ml-2 text-sm">
          ← All products
        </Link>
        <h1 className="h1">New product</h1>
        <p className="mt-1 text-sm text-fg-secondary">Save it first; then add pack sizes, prices and stock.</p>
      </div>
      <ProductForm product={null} onSaved={(p) => router.replace(`/admin/products/${p.id}`)} />
    </div>
  );
}
