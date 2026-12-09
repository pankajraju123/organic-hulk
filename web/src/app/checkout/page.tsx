import type { Metadata } from "next";
import { CheckoutView } from "@/components/CheckoutView";
import { RequireAuth } from "@/components/RequireAuth";

export const metadata: Metadata = { title: "Checkout" };

export default function CheckoutPage() {
  return (
    <RequireAuth>
      <CheckoutView />
    </RequireAuth>
  );
}
