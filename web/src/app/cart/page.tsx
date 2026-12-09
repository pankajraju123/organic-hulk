import type { Metadata } from "next";
import { CartView } from "@/components/CartView";
import { RequireAuth } from "@/components/RequireAuth";

export const metadata: Metadata = { title: "Cart" };

export default function CartPage() {
  return (
    <RequireAuth>
      <CartView />
    </RequireAuth>
  );
}
