"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
import { api, ApiError, newIdempotencyKey } from "@/lib/client/api";
import { closePaymentWindow, openPaymentWindow, pointPaymentWindow } from "@/lib/client/payment-window";
import { useStore } from "@/lib/client/store";
import { formatINR } from "@/lib/money";
import type { AddressList, AddressOut, CartOut, OrderOut, PaymentSessionOut, PlaceOrder } from "@/lib/types";
import { AddressForm, AddressText } from "./AddressForm";
import { CartSummary } from "./CartSummary";
import { Alert, Spinner } from "./ui";

type Method = PlaceOrder["payment_method"];

export function CheckoutView() {
  const router = useRouter();
  const { cart, setCart } = useStore();
  const [addresses, setAddresses] = useState<AddressOut[] | null>(null);
  const [addressId, setAddressId] = useState<string | null>(null);
  const [adding, setAdding] = useState(false);
  const [method, setMethod] = useState<Method>("cod");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<{ text: string; toCart?: boolean } | null>(null);
  // One Idempotency-Key per distinct order request; a retry of the same body reuses it.
  const keyRef = useRef<{ body: string; key: string } | null>(null);

  const applyAddresses = useCallback((list: AddressOut[], select?: string) => {
    setAddresses(list);
    setAddressId((current) => select ?? current ?? list.find((a) => a.is_default)?.id ?? list[0]?.id ?? null);
    if (list.length === 0) setAdding(true);
  }, []);
  const loadAddresses = useCallback(
    async (select?: string) => applyAddresses((await api<AddressList>("/addresses")).data, select),
    [applyAddresses],
  );

  useEffect(() => {
    api<CartOut>("/cart").then(setCart, () => undefined);
    api<AddressList>("/addresses").then(
      (r) => applyAddresses(r.data),
      () => setError({ text: "Could not load your addresses." }),
    );
  }, [setCart, applyAddresses]);

  async function placeOrder() {
    if (!cart || !addressId) return;
    // Open the payment popup now, inside the click, or the browser blocks it.
    const popup = method === "online" ? openPaymentWindow() : null;
    setBusy(true);
    setError(null);
    const body: PlaceOrder = {
      address_id: addressId,
      payment_method: method,
      expected_total: cart.summary.total,
    };
    const serialized = JSON.stringify(body);
    if (keyRef.current?.body !== serialized) keyRef.current = { body: serialized, key: newIdempotencyKey() };
    try {
      const order = await api<OrderOut>("/orders", {
        method: "POST",
        body,
        idempotencyKey: keyRef.current.key,
      });
      keyRef.current = null;
      setCart(await api<CartOut>("/cart").catch(() => null));
      if (method === "online") {
        try {
          const session = await api<PaymentSessionOut>(`/orders/${order.id}/payments`, {
            method: "POST",
            idempotencyKey: newIdempotencyKey(),
          });
          if (session.checkout_url && popup) pointPaymentWindow(session.checkout_url);
          else closePaymentWindow();
        } catch {
          closePaymentWindow(); // the order page offers "Pay now"
        }
      }
      router.push(`/orders/${order.id}?placed=1`);
    } catch (e) {
      closePaymentWindow();
      if (!(e instanceof ApiError)) {
        setError({ text: "Could not place the order." });
      } else if (e.code === "price_changed") {
        setCart(await api<CartOut>("/cart").catch(() => cart));
        setError({ text: "Prices changed since you opened checkout. Please review the new total and place the order again." });
      } else if (e.code === "cart_not_ready" || e.code === "cart_empty") {
        setError({ text: e.message, toCart: true });
      } else if (e.code === "cod_limit_exceeded") {
        const max = (e.details[0]?.meta as { max_amount?: number } | undefined)?.max_amount;
        setError({
          text: `Cash on Delivery is available up to ${max ? formatINR(max) : "a limit"}. Please choose online payment.`,
        });
      } else if (e.code === "address_not_found") {
        await loadAddresses();
        setError({ text: "That address no longer exists. Please choose another." });
      } else {
        setError({ text: e.message });
      }
    } finally {
      setBusy(false);
    }
  }

  if (!cart || !addresses) return <Spinner />;
  if (cart.items.length === 0) {
    return (
      <div className="py-12 text-center">
        <h1 className="h1">Nothing to check out</h1>
        <Link href="/" className="btn-primary mt-6">
          Browse products
        </Link>
      </div>
    );
  }

  const radio = (selected: boolean) =>
    `card flex min-h-12 cursor-pointer gap-3 p-4 ${selected ? "border-primary ring-1 ring-primary" : ""}`;

  return (
    <>
      <h1 className="h1 mb-4">Checkout</h1>
      <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
        <div className="space-y-8">
          <section>
            <h2 className="h2 mb-3">1. Delivery address</h2>
            <div className="space-y-3" role="radiogroup" aria-label="Delivery address">
              {addresses.map((a) => (
                <label key={a.id} className={radio(a.id === addressId)}>
                  <input
                    type="radio"
                    name="address"
                    className="mt-1 size-5"
                    checked={a.id === addressId}
                    onChange={() => setAddressId(a.id)}
                  />
                  <AddressText a={a} />
                </label>
              ))}
            </div>
            {adding ? (
              <div className="card mt-3 p-4">
                <AddressForm
                  onSaved={(a) => {
                    setAdding(false);
                    void loadAddresses(a.id);
                  }}
                  onCancel={addresses.length ? () => setAdding(false) : undefined}
                />
              </div>
            ) : (
              <button type="button" className="btn-text mt-2" onClick={() => setAdding(true)}>
                + Add a new address
              </button>
            )}
          </section>

          <section>
            <h2 className="h2 mb-3">2. Payment</h2>
            <div className="space-y-3" role="radiogroup" aria-label="Payment method">
              <label className={radio(method === "cod")}>
                <input type="radio" name="method" className="mt-1 size-5" checked={method === "cod"} onChange={() => setMethod("cod")} />
                <span>
                  <strong>Cash on Delivery</strong>
                  <span className="block text-sm text-fg-secondary">Pay when the order arrives.</span>
                </span>
              </label>
              <label className={radio(method === "online")}>
                <input type="radio" name="method" className="mt-1 size-5" checked={method === "online"} onChange={() => setMethod("online")} />
                <span>
                  <strong>Pay online</strong>
                  <span className="block text-sm text-fg-secondary">
                    UPI, cards, netbanking. In development this opens the simulated gateway (no real money)
                    in a popup.
                  </span>
                </span>
              </label>
            </div>
          </section>

          <section>
            <h2 className="h2 mb-3">3. Items</h2>
            <ul className="card divide-y divide-line">
              {cart.items.map((i) => (
                <li key={i.variant_id} className="tabular flex justify-between gap-4 p-3 text-sm">
                  <span>
                    {i.product_title} · {i.variant_name} × {i.quantity}
                  </span>
                  <span className="font-semibold">{formatINR(i.line_total.amount)}</span>
                </li>
              ))}
            </ul>
          </section>
        </div>

        <aside className="space-y-3">
          <CartSummary cart={cart} />
          {error && (
            <Alert tone="error">
              {error.text}{" "}
              {error.toCart && (
                <Link href="/cart" className="font-semibold underline">
                  Review cart
                </Link>
              )}
            </Alert>
          )}
          <button
            type="button"
            className="btn-primary w-full"
            disabled={busy || !addressId || !cart.can_checkout || adding}
            onClick={placeOrder}
          >
            {busy
              ? "Placing order…"
              : method === "cod"
                ? `Place order · ${formatINR(cart.summary.total.amount)}`
                : `Pay ${formatINR(cart.summary.total.amount)}`}
          </button>
          {!cart.can_checkout && (
            <Alert tone="warning">
              Some items need attention. <Link href="/cart" className="underline">Review cart</Link>
            </Alert>
          )}
          <p className="text-xs text-fg-tertiary">
            Prices include GST. CGST + SGST or IGST is worked out from the delivery state.
          </p>
        </aside>
      </div>
    </>
  );
}
