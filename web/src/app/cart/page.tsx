import type { Metadata } from "next";
import { CartView } from "@/components/CartView";
import { RequireAuth } from "@/components/RequireAuth";

export const metadata: Metadata = { title: "Cart" };

export default function CartPage() {
  return (
    <div className="container-page py-8 md:py-12">
      <RequireAuth>
        <CartView />
      </RequireAuth>
    </div>
  );
}
