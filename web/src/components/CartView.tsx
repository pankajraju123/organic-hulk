"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api, ApiError } from "@/lib/client/api";
import { useStore } from "@/lib/client/store";
import { formatINR } from "@/lib/money";
import type { CartItemOut, CartOut } from "@/lib/types";
import { CartSummary } from "./CartSummary";
import { Alert, Badge, Price, ProductTile, QuantityStepper, Spinner } from "./ui";

function LineStatus({ item }: { item: CartItemOut }) {
  switch (item.status) {
    case "insufficient_stock":
      return <Badge tone="warning">Only {item.available_quantity} left</Badge>;
    case "out_of_stock":
      return <Badge tone="error">Out of stock</Badge>;
    case "unavailable":
      return <Badge tone="neutral">No longer available</Badge>;
    default:
      return <Badge tone="ok">In stock</Badge>;
  }
}

function PriceChange({ item }: { item: CartItemOut }) {
  if (!item.price_changed) return null;
  const diff = item.unit_price.amount - item.added_unit_price.amount;
  return diff < 0 ? (
    <Badge tone="ok">Price dropped by {formatINR(-diff)}</Badge>
  ) : (
    <Badge tone="warning">Price increased by {formatINR(diff)}</Badge>
  );
}

export function CartView() {
  const { cart, setCart } = useStore();
  const [busyId, setBusyId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Always show live prices and stock when the page opens.
  useEffect(() => {
    api<CartOut>("/cart").then(setCart, () => undefined);
  }, [setCart]);

  async function change(variantId: string, quantity: number | null) {
    setBusyId(variantId);
    setError(null);
    try {
      const updated =
        quantity === null
          ? await api<CartOut>(`/cart/items/${variantId}`, { method: "DELETE" })
          : await api<CartOut>(`/cart/items/${variantId}`, { method: "PUT", body: { quantity } });
      setCart(updated);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not update the cart.");
      setCart(await api<CartOut>("/cart").catch(() => cart));
    } finally {
      setBusyId(null);
    }
  }

  if (!cart) return <Spinner />;
  if (cart.items.length === 0) {
    return (
      <div className="py-12 text-center">
        <h1 className="text-3xl leading-10 font-bold">Your cart is empty</h1>
        <Link href="/" className="btn-primary mt-6">
          Browse products
        </Link>
      </div>
    );
  }

  return (
    <>
      <h1 className="h1 mb-4">Cart</h1>
      {error && (
        <div className="mb-4">
          <Alert tone="error">{error}</Alert>
        </div>
      )}
      <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
        <ul className="space-y-3">
          {cart.items.map((item) => {
            const busy = busyId === item.variant_id;
            const sellable = item.status !== "unavailable" && item.max_quantity > 0;
            return (
              <li key={item.variant_id} className="card flex gap-4 p-3">
                <div className="w-20 shrink-0">
                  <ProductTile title={item.product_title} />
                </div>
                <div className="min-w-0 flex-1">
                  <Link href={`/products/${item.product_slug}`} className="font-semibold hover:underline">
                    {item.product_title}
                  </Link>
                  <p className="text-sm text-fg-secondary">{item.variant_name}</p>
                  <div className="mt-1 flex flex-wrap gap-2">
                    <LineStatus item={item} />
                    <PriceChange item={item} />
                  </div>
                  <div className="mt-2 flex flex-wrap items-center gap-3">
                    {sellable && (
                      <QuantityStepper
                        label={`Quantity of ${item.product_title}`}
                        value={item.quantity}
                        max={Math.max(item.max_quantity, item.quantity)}
                        disabled={busy}
                        onChange={(q) => change(item.variant_id, q)}
                      />
                    )}
                    {item.status === "insufficient_stock" && item.max_quantity > 0 && (
                      <button
                        type="button"
                        className="btn-text text-sm"
                        disabled={busy}
                        onClick={() => change(item.variant_id, item.max_quantity)}
                      >
                        Reduce to {item.max_quantity}
                      </button>
                    )}
                    <button
                      type="button"
                      className="btn-text text-sm text-error"
                      disabled={busy}
                      onClick={() => change(item.variant_id, null)}
                    >
                      Remove
                    </button>
                  </div>
                </div>
                <div className="text-right">
                  <Price money={item.line_total} />
                  <p className="tabular text-xs text-fg-tertiary">{formatINR(item.unit_price.amount)} each</p>
                </div>
              </li>
            );
          })}
        </ul>
        <div className="space-y-3">
          <CartSummary cart={cart} />
          {!cart.can_checkout && (
            <Alert tone="warning">Fix or remove the highlighted items to check out.</Alert>
          )}
          {cart.can_checkout ? (
            <Link href="/checkout" className="btn-primary w-full">
              Checkout
            </Link>
          ) : (
            <button type="button" className="btn-primary w-full" disabled>
              Checkout
            </button>
          )}
        </div>
      </div>
    </>
  );
}
