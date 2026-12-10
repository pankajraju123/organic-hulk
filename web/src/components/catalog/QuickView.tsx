"use client";
import { ArrowRight, X } from "lucide-react";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/client/api";
import type { ProductDetail } from "@/lib/types";
import { Alert, Price, ProductBadge, ProductImage, Spinner } from "../ui";
import { AddToCart } from "./AddToCart";
import { PackSizePicker } from "./PackSizePicker";

/** Modal product preview (native <dialog>: focus trap and Escape built in). */
export function QuickView({ slug, onClose }: { slug: string; onClose: () => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  const [product, setProduct] = useState<ProductDetail | null>(null);
  const [failed, setFailed] = useState(false);
  const [variantId, setVariantId] = useState<string | null>(null);

  useEffect(() => {
    ref.current?.showModal();
    api<ProductDetail>(`/products/${slug}`).then(
      (p) => {
        setProduct(p);
        setVariantId((p.variants.find((v) => v.in_stock) ?? p.variants[0])?.id ?? null);
      },
      () => setFailed(true),
    );
  }, [slug]);

  const variant = product?.variants.find((v) => v.id === variantId);

  return (
    <dialog
      ref={ref}
      onClose={onClose}
      onClick={(e) => e.target === ref.current && ref.current?.close()}
      aria-label={product ? `Quick view: ${product.title}` : "Quick view"}
      className="m-auto w-[min(56rem,calc(100%-2rem))] rounded-3xl border border-line bg-canvas p-0 text-fg shadow-e3 backdrop:bg-fg/40 backdrop:backdrop-blur-sm"
    >
      <div className="relative grid gap-6 p-5 md:grid-cols-2 md:p-6">
        <button
          type="button"
          onClick={() => ref.current?.close()}
          className="absolute top-3 right-3 z-10 flex size-10 items-center justify-center rounded-full bg-raised text-fg shadow-e1 hover:bg-muted"
          aria-label="Close quick view"
        >
          <X aria-hidden className="size-5" />
        </button>
        {failed ? (
          <div className="md:col-span-2">
            <Alert tone="error">Could not load this product.</Alert>
          </div>
        ) : !product || !variant ? (
          <div className="md:col-span-2">
            <Spinner />
          </div>
        ) : (
          <>
            <ProductImage
              image={product.images[0]}
              title={product.title}
              categorySlug={product.category?.slug}
              sizes="(min-width: 768px) 28rem, 100vw"
              rounded="rounded-2xl"
            />
            <div className="flex flex-col gap-4">
              <div className="flex flex-wrap gap-2 pr-10">
                {product.badges.map((b) => (
                  <ProductBadge key={b} badge={b} />
                ))}
              </div>
              <div>
                {product.category && (
                  <p className="eyebrow text-fg-secondary">{product.category.name}</p>
                )}
                <h2 className="h2 mt-1">{product.title}</h2>
                {product.short_note && <p className="mt-2 text-fg-secondary">{product.short_note}</p>}
              </div>
              <div>
                <Price money={variant.price} unit={product.unit_label} large />
                <p className="text-sm text-fg-secondary">Inclusive of all taxes</p>
              </div>
              <PackSizePicker variants={product.variants} selectedId={variant.id} onSelect={setVariantId} />
              <div className="flex flex-wrap items-center gap-3">
                <AddToCart variantId={variant.id} available={variant.available_quantity} title={product.title} />
                <Link href={`/products/${product.slug}`} className="btn-text text-sm">
                  Full details <ArrowRight aria-hidden className="size-4" />
                </Link>
              </div>
            </div>
          </>
        )}
      </div>
    </dialog>
  );
}
