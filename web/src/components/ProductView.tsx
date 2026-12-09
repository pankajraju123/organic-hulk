"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { api, ApiError } from "@/lib/client/api";
import { useStore } from "@/lib/client/store";
import { formatINR, formatRate } from "@/lib/money";
import type { CartOut, ProductDetail } from "@/lib/types";
import { Alert, Badge, Price, ProductTile, QuantityStepper } from "./ui";

const MAX_PER_ITEM = 10; // API default; the cart response carries the live value

export function ProductView({ product }: { product: ProductDetail }) {
  const { user, cart, setCart } = useStore();
  const router = useRouter();
  const firstInStock = product.variants.find((v) => v.in_stock) ?? product.variants[0];
  const [variantId, setVariantId] = useState(firstInStock?.id);
  const [qty, setQty] = useState(1);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<{ tone: "ok" | "error"; text: string } | null>(null);

  const variant = product.variants.find((v) => v.id === variantId) ?? firstInStock;
  if (!variant) return <Alert tone="neutral">This product has no variants for sale.</Alert>;

  const inCart = cart?.items.find((i) => i.variant_id === variant.id)?.quantity ?? 0;
  const cap = cart?.max_quantity_per_item ?? MAX_PER_ITEM;
  const canAdd = Math.max(Math.min(cap, variant.available_quantity) - inCart, 0);

  async function addToCart() {
    if (!user) {
      router.push(`/sign-in?next=${encodeURIComponent(`/products/${product.slug}`)}`);
      return;
    }
    setBusy(true);
    setMessage(null);
    try {
      // PUT sets the quantity (idempotent), so add = current + chosen.
      const updated = await api<CartOut>(`/cart/items/${variant.id}`, {
        method: "PUT",
        body: { quantity: inCart + qty },
      });
      setCart(updated);
      setQty(1);
      setMessage({ tone: "ok", text: `Added ${qty} to your cart.` });
    } catch (e) {
      setMessage({ tone: "error", text: e instanceof ApiError ? e.message : "Could not add to cart." });
    } finally {
      setBusy(false);
    }
  }

  const stock = !variant.in_stock ? (
    <Badge tone="error">Out of stock</Badge>
  ) : variant.available_quantity <= 5 ? (
    <Badge tone="warning">Only {variant.available_quantity} left</Badge>
  ) : (
    <Badge tone="ok">In stock</Badge>
  );

  return (
    <div className="grid gap-8 md:grid-cols-2">
      <div className="mx-auto w-full max-w-md">
        <ProductTile title={product.title} size="lg" />
      </div>
      <div>
        <h1 className="text-lg leading-6 font-semibold md:text-2xl md:leading-8">{product.title}</h1>
        <div className="mt-3">
          <Price money={variant.price} large />
          <p className="text-sm text-fg-secondary">Inclusive of all taxes</p>
        </div>

        {product.variants.length > 1 && (
          <fieldset className="mt-6">
            <legend className="label">Choose an option</legend>
            <div className="flex flex-wrap gap-2">
              {product.variants.map((v) => {
                const selected = v.id === variant.id;
                return (
                  <button
                    key={v.id}
                    type="button"
                    aria-pressed={selected}
                    onClick={() => {
                      setVariantId(v.id);
                      setQty(1);
                      setMessage(null);
                    }}
                    className={`min-h-12 rounded-md border px-4 text-sm ${
                      selected
                        ? "border-primary bg-ok-bg font-semibold text-fg"
                        : "border-line-strong bg-surface text-fg-secondary"
                    } ${v.in_stock ? "" : "line-through opacity-60"}`}
                  >
                    {v.name}
                    <span className="tabular block text-xs">{formatINR(v.price.amount)}</span>
                  </button>
                );
              })}
            </div>
          </fieldset>
        )}

        <div className="mt-6 flex flex-wrap items-center gap-3">{stock}</div>

        {variant.in_stock && (
          <div className="mt-4 flex flex-wrap items-center gap-3">
            <QuantityStepper
              label="Quantity"
              value={Math.min(qty, Math.max(canAdd, 1))}
              max={Math.max(canAdd, 1)}
              onChange={setQty}
              disabled={canAdd === 0}
            />
            <button type="button" className="btn-primary" disabled={busy || canAdd === 0} onClick={addToCart}>
              {busy ? "Adding…" : "Add to cart"}
            </button>
          </div>
        )}
        {inCart > 0 && (
          <p className="mt-2 text-sm text-fg-secondary">
            {inCart} in your cart · <Link href="/cart" className="text-link underline">View cart</Link>
            {canAdd === 0 && " (that's the most you can buy)"}
          </p>
        )}
        {message && (
          <div className="mt-3">
            <Alert tone={message.tone}>
              {message.text}{" "}
              {message.tone === "ok" && (
                <Link href="/cart" className="font-semibold underline">
                  Go to cart
                </Link>
              )}
            </Alert>
          </div>
        )}

        <dl className="mt-6 grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm text-fg-secondary">
          <dt>GST</dt>
          <dd className="tabular">
            {formatRate(variant.gst_rate_bps)} included ({formatINR(variant.gst_included.amount)} per unit)
          </dd>
          {product.gst.hsn_code && (
            <>
              <dt>HSN</dt>
              <dd>{product.gst.hsn_code}</dd>
            </>
          )}
          <dt>SKU</dt>
          <dd>{variant.sku}</dd>
        </dl>
        {product.description && <p className="mt-6 leading-6">{product.description}</p>}
      </div>
    </div>
  );
}
