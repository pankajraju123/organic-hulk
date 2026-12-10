"use client";
import { ArrowRight, ShoppingBag, X } from "lucide-react";
import Link from "next/link";
import { useEffect, useRef } from "react";
import { api } from "@/lib/client/api";
import { useStore } from "@/lib/client/store";
import type { CartOut } from "@/lib/types";
import { CartLine } from "./CartLine";
import { CartSummary } from "./CartSummary";
import { Alert } from "./ui";

/** Slide-over cart. Escape / backdrop closes; focus moves in on open and back on close. */
export function CartDrawer() {
  const { cart, setCart, cartOpen, setCartOpen, user, cartError } = useStore();
  const closeRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!cartOpen) return;
    const previous = document.activeElement as HTMLElement | null;
    closeRef.current?.focus();
    document.body.style.overflow = "hidden";
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setCartOpen(false);
    document.addEventListener("keydown", onKey);
    if (user) api<CartOut>("/cart").then(setCart, () => undefined); // live prices and stock
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
      previous?.focus();
    };
  }, [cartOpen, user, setCart, setCartOpen]);

  const close = () => setCartOpen(false);
  const items = cart?.items ?? [];

  return (
    <div className={`fixed inset-0 z-50 ${cartOpen ? "" : "pointer-events-none"}`} aria-hidden={!cartOpen}>
      <div
        className={`absolute inset-0 bg-fg/40 backdrop-blur-[2px] transition-opacity duration-200 ${cartOpen ? "opacity-100" : "opacity-0"}`}
        onClick={close}
      />
      <aside
        role="dialog"
        aria-modal="true"
        aria-label="Shopping cart"
        inert={!cartOpen}
        className={`absolute inset-y-0 right-0 flex w-full max-w-md flex-col bg-canvas shadow-e3 transition-transform duration-[250ms] ease-(--ease-standard) ${cartOpen ? "translate-x-0" : "translate-x-full"}`}
      >
        <div className="flex items-center justify-between border-b border-line px-5 py-4">
          <h2 className="display text-2xl">
            Your cart{" "}
            {cart && cart.item_count > 0 && (
              <span className="tabular font-sans text-base font-normal text-fg-secondary">({cart.item_count})</span>
            )}
          </h2>
          <button
            ref={closeRef}
            type="button"
            onClick={close}
            className="flex size-11 items-center justify-center rounded-full hover:bg-surface"
            aria-label="Close cart"
          >
            <X aria-hidden className="size-5" />
          </button>
        </div>

        {!user ? (
          <div className="flex flex-1 flex-col items-center justify-center gap-4 p-8 text-center">
            <ShoppingBag aria-hidden className="size-10 text-fg-tertiary" strokeWidth={1.25} />
            <p className="text-fg-secondary">Sign in to add items and see your cart.</p>
            <Link href="/sign-in" onClick={close} className="btn-primary">
              Sign in
            </Link>
          </div>
        ) : items.length === 0 ? (
          <div className="flex flex-1 flex-col items-center justify-center gap-4 p-8 text-center">
            <ShoppingBag aria-hidden className="size-10 text-fg-tertiary" strokeWidth={1.25} />
            <p className="display text-xl">Your cart is empty</p>
            <Link href="/#catalog" onClick={close} className="btn-primary">
              Browse products
            </Link>
          </div>
        ) : (
          <>
            <div className="flex-1 overflow-y-auto px-5">
              {cartError && (
                <div className="pt-4">
                  <Alert tone="error">{cartError}</Alert>
                </div>
              )}
              <ul className="divide-y divide-line">
                {items.map((item) => (
                  <CartLine key={item.variant_id} item={item} onNavigate={close} />
                ))}
              </ul>
            </div>
            {cart && (
              <div className="space-y-3 border-t border-line bg-surface px-5 py-4">
                <CartSummary cart={cart} />
                {cart.can_checkout ? (
                  <Link href="/checkout" onClick={close} className="btn-primary w-full">
                    Checkout <ArrowRight aria-hidden className="size-4" />
                  </Link>
                ) : (
                  <Alert tone="warning">Fix or remove the highlighted items to check out.</Alert>
                )}
                <Link href="/cart" onClick={close} className="btn-text w-full text-sm">
                  View full cart
                </Link>
              </div>
            )}
          </>
        )}
      </aside>
    </div>
  );
}
