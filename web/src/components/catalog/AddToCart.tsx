"use client";
import { ShoppingBag } from "lucide-react";
import { useCartQuantity, useStore } from "@/lib/client/store";
import { QuantityStepper } from "../ui";

const MAX_PER_ITEM = 10; // API default; the cart response carries the live value

/** "Add to cart" that becomes an inline − n + stepper once the variant is in the cart. */
export function AddToCart({
  variantId,
  available,
  title,
  full = false,
}: {
  variantId: string;
  available: number;
  title: string;
  full?: boolean;
}) {
  const { cart, setQuantity, busyVariant } = useStore();
  const qty = useCartQuantity(variantId);
  const busy = busyVariant === variantId;
  const max = Math.min(cart?.max_quantity_per_item ?? MAX_PER_ITEM, available);

  if (available <= 0) {
    return (
      <button type="button" className={`btn-secondary ${full ? "w-full" : ""}`} disabled>
        Out of stock
      </button>
    );
  }
  if (qty > 0) {
    return (
      <QuantityStepper
        label={`Quantity of ${title} in cart`}
        value={qty}
        min={0}
        max={Math.max(max, qty)}
        disabled={busy}
        onChange={(next) => setQuantity(variantId, next)}
        size="sm"
      />
    );
  }
  return (
    <button
      type="button"
      className={`btn-primary min-h-10 px-4 text-sm ${full ? "w-full" : ""}`}
      disabled={busy}
      onClick={() => setQuantity(variantId, 1)}
    >
      <ShoppingBag aria-hidden className="size-4" />
      {busy ? "Adding…" : "Add to cart"}
    </button>
  );
}
