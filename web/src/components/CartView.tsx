"use client";
import { ArrowRight, ShoppingBag } from "lucide-react";
import Link from "next/link";
import { useEffect } from "react";
import { api } from "@/lib/client/api";
import { useStore } from "@/lib/client/store";
import type { CartOut } from "@/lib/types";
import { CartLine } from "./CartLine";
import { CartSummary } from "./CartSummary";
import { Alert, Spinner } from "./ui";

export function CartView() {
  const { cart, setCart, cartError } = useStore();

  // Always show live prices and stock when the page opens.
  useEffect(() => {
    api<CartOut>("/cart").then(setCart, () => undefined);
  }, [setCart]);

  if (!cart) return <Spinner />;
  if (cart.items.length === 0) {
    return (
      <div className="flex flex-col items-center py-16 text-center">
        <ShoppingBag aria-hidden className="size-12 text-fg-tertiary" strokeWidth={1.25} />
        <h1 className="h1 mt-4">Your cart is empty</h1>
        <p className="mt-2 text-fg-secondary">Grains, oils, honey and more are waiting.</p>
        <Link href="/#catalog" className="btn-primary mt-8">
          Browse products
        </Link>
      </div>
    );
  }

  return (
    <>
      <h1 className="h1 mb-8">Your cart</h1>
      <div className="grid gap-8 lg:grid-cols-[1fr_380px]">
        <div className="card px-5">
          {cartError && (
            <div className="pt-4">
              <Alert tone="error">{cartError}</Alert>
            </div>
          )}
          <ul className="divide-y divide-line">
            {cart.items.map((item) => (
              <CartLine key={item.variant_id} item={item} />
            ))}
          </ul>
        </div>
        <aside className="card h-fit space-y-4 p-5 lg:sticky lg:top-24">
          <h2 className="display text-xl">Order summary</h2>
          <CartSummary cart={cart} />
          {cart.can_checkout ? (
            <Link href="/checkout" className="btn-primary w-full">
              Checkout <ArrowRight aria-hidden className="size-4" />
            </Link>
          ) : (
            <>
              <Alert tone="warning">Fix or remove the highlighted items to check out.</Alert>
              <button type="button" className="btn-primary w-full" disabled>
                Checkout
              </button>
            </>
          )}
        </aside>
      </div>
    </>
  );
}
