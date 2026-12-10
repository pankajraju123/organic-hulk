import type { Metadata } from "next";
import { OrdersList } from "@/components/OrdersList";
import { RequireAuth } from "@/components/RequireAuth";

export const metadata: Metadata = { title: "Orders" };

export default function OrdersPage() {
  return (
    <div className="container-page py-8 md:py-12">
      <RequireAuth>
        <OrdersList />
      </RequireAuth>
    </div>
  );
}
