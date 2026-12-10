"use client";
import { ShieldCheck, ShoppingBag, Truck, Wallet } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { catalogHref, LOW_STOCK } from "@/lib/catalog-ui";
import { useCartQuantity, useStore } from "@/lib/client/store";
import { formatINR, formatRate } from "@/lib/money";
import type { ProductDetail } from "@/lib/types";
import { Alert, Badge, CheckItem, LowStockPill, Price, ProductBadge, ProductImage, QuantityStepper } from "../ui";
import { PackSizePicker } from "./PackSizePicker";

const MAX_PER_ITEM = 10;

function Gallery({ product }: { product: ProductDetail }) {
  const [index, setIndex] = useState(0);
  const images = product.images;
  return (
    <div className="lg:sticky lg:top-24">
      <ProductImage
        image={images[index]}
        title={product.title}
        categorySlug={product.category?.slug}
        sizes="(min-width: 1024px) 50vw, 100vw"
        rounded="rounded-3xl"
        priority
      />
      {images.length > 1 && (
        <div className="mt-3 flex gap-3" role="group" aria-label="Product images">
          {images.map((img, i) => (
            <button
              key={img.url}
              type="button"
              aria-label={`Show image ${i + 1}: ${img.alt}`}
              aria-pressed={i === index}
              onClick={() => setIndex(i)}
              className={`w-20 rounded-xl border-2 p-0.5 ${i === index ? "border-primary" : "border-transparent hover:border-line-strong"}`}
            >
              <ProductImage image={img} title={img.alt} sizes="80px" aspect="aspect-square" rounded="rounded-lg" />
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

export function ProductView({ product }: { product: ProductDetail }) {
  const { cart, setQuantity, busyVariant, setCartOpen, cartError } = useStore();
  const first = product.variants.find((v) => v.in_stock) ?? product.variants[0];
  const [variantId, setVariantId] = useState(first?.id);
  const [qty, setQty] = useState(1);
  const variant = product.variants.find((v) => v.id === variantId) ?? first;
  const inCart = useCartQuantity(variant?.id);
  if (!variant) return <Alert tone="neutral">This product has no pack sizes for sale.</Alert>;

  const cap = cart?.max_quantity_per_item ?? MAX_PER_ITEM;
  const canAdd = Math.max(Math.min(cap, variant.available_quantity) - inCart, 0);
  const busy = busyVariant === variant.id;

  async function add() {
    await setQuantity(variant.id, inCart + Math.min(qty, canAdd));
    setQty(1);
    setCartOpen(true);
  }

  return (
    <div className="grid gap-10 lg:grid-cols-2 lg:gap-16">
      <Gallery product={product} />
      <div>
        <nav aria-label="Breadcrumb" className="text-sm text-fg-secondary">
          <Link href="/" className="hover:text-fg hover:underline">Home</Link>
          {product.category && (
            <>
              <span aria-hidden className="mx-2">/</span>
              <Link href={catalogHref({ category: product.category.slug, sort: "featured" })} className="hover:text-fg hover:underline">
                {product.category.name}
              </Link>
            </>
          )}
        </nav>
        {product.badges.length > 0 && (
          <div className="mt-5 flex flex-wrap gap-2">
            {product.badges.map((b) => (
              <ProductBadge key={b} badge={b} />
            ))}
          </div>
        )}
        <h1 className="h1 mt-4 md:text-[2.5rem] md:leading-[1.15]">{product.title}</h1>
        {product.short_note && <p className="mt-3 text-lg text-fg-secondary">{product.short_note}</p>}

        <div className="mt-6 flex flex-wrap items-end gap-x-4 gap-y-2">
          <Price money={variant.price} unit={product.unit_label} large />
          <span className="tabular pb-1 text-sm text-fg-secondary">{variant.name}</span>
        </div>
        <p className="text-sm text-fg-secondary">Inclusive of all taxes</p>

        <div className="mt-8">
          <PackSizePicker
            variants={product.variants}
            selectedId={variant.id}
            onSelect={(id) => {
              setVariantId(id);
              setQty(1);
            }}
          />
        </div>

        <div className="mt-6 flex flex-wrap items-center gap-2">
          {!variant.in_stock ? (
            <Badge tone="error">Out of stock</Badge>
          ) : variant.available_quantity <= LOW_STOCK ? (
            <LowStockPill count={variant.available_quantity} />
          ) : (
            <Badge tone="ok">In stock</Badge>
          )}
        </div>

        {variant.in_stock && (
          <div className="mt-4 flex flex-wrap items-center gap-3">
            <QuantityStepper
              label="Quantity"
              value={Math.min(qty, Math.max(canAdd, 1))}
              max={Math.max(canAdd, 1)}
              onChange={setQty}
              disabled={canAdd === 0}
            />
            <button type="button" className="btn-primary min-h-12 flex-1 sm:flex-none sm:px-8" disabled={busy || canAdd === 0} onClick={add}>
              <ShoppingBag aria-hidden className="size-4" />
              {busy ? "Adding…" : `Add to cart · ${formatINR(variant.price.amount * Math.min(qty, Math.max(canAdd, 1)))}`}
            </button>
          </div>
        )}
        {inCart > 0 && (
          <p className="mt-3 text-sm text-fg-secondary">
            {inCart} in your cart
            {canAdd === 0 && " (that's the most you can buy)"} ·{" "}
            <button type="button" className="text-link underline underline-offset-4" onClick={() => setCartOpen(true)}>
              View cart
            </button>
          </p>
        )}
        {cartError && (
          <div className="mt-3">
            <Alert tone="error">{cartError}</Alert>
          </div>
        )}

        <ul className="mt-8 grid gap-3 rounded-2xl border border-line bg-surface p-4 text-sm sm:grid-cols-3">
          <li className="flex gap-2"><Truck aria-hidden className="size-4 shrink-0 text-primary" /> Free delivery over ₹499</li>
          <li className="flex gap-2"><Wallet aria-hidden className="size-4 shrink-0 text-primary" /> COD up to ₹2,000</li>
          <li className="flex gap-2"><ShieldCheck aria-hidden className="size-4 shrink-0 text-primary" /> GST invoice included</li>
        </ul>

        {product.tags.length > 0 && (
          <section className="mt-10">
            <h2 className="eyebrow text-fg-tertiary">Highlights</h2>
            <ul className="mt-3 flex flex-wrap gap-2">
              {product.tags.map((t) => (
                <li key={t} className="rounded-full border border-line bg-raised px-3 py-1.5 text-sm">{t}</li>
              ))}
            </ul>
          </section>
        )}

        {product.description && (
          <section className="mt-10">
            <h2 className="eyebrow text-fg-tertiary">About this product</h2>
            <p className="mt-3 leading-7">{product.description}</p>
          </section>
        )}

        <section className="mt-10">
          <h2 className="eyebrow text-fg-tertiary">Specifications</h2>
          <table className="mt-3 w-full overflow-hidden rounded-2xl border border-line text-sm">
            <tbody className="divide-y divide-line">
              {product.specs.map((s) => (
                <tr key={s.label} className="even:bg-surface">
                  <th scope="row" className="w-2/5 px-4 py-3 text-left font-medium text-fg-secondary">{s.label}</th>
                  <td className="px-4 py-3">{s.value}</td>
                </tr>
              ))}
              <tr className="even:bg-surface">
                <th scope="row" className="w-2/5 px-4 py-3 text-left font-medium text-fg-secondary">Pack size</th>
                <td className="tabular px-4 py-3">{variant.name}</td>
              </tr>
              <tr className="even:bg-surface">
                <th scope="row" className="px-4 py-3 text-left font-medium text-fg-secondary">GST</th>
                <td className="tabular px-4 py-3">
                  {formatRate(variant.gst_rate_bps)} included ({formatINR(variant.gst_included.amount)} per {product.unit_label})
                </td>
              </tr>
              {product.gst.hsn_code && (
                <tr className="even:bg-surface">
                  <th scope="row" className="px-4 py-3 text-left font-medium text-fg-secondary">HSN</th>
                  <td className="tabular px-4 py-3">{product.gst.hsn_code}</td>
                </tr>
              )}
              <tr className="even:bg-surface">
                <th scope="row" className="px-4 py-3 text-left font-medium text-fg-secondary">SKU</th>
                <td className="tabular px-4 py-3">{variant.sku}</td>
              </tr>
            </tbody>
          </table>
          <ul className="mt-4 space-y-1.5 text-sm text-fg-secondary">
            <CheckItem>Prices shown include GST; the tax split appears on your order.</CheckItem>
          </ul>
        </section>
      </div>
    </div>
  );
}
