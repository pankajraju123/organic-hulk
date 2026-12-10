import type { Metadata } from "next";
import { Suspense } from "react";
import { AdminOrderView } from "@/components/admin/AdminOrderView";
import { Spinner } from "@/components/ui";

export const metadata: Metadata = { title: "Order" };

async function View({ params }: Pick<PageProps<"/admin/orders/[id]">, "params">) {
  const { id } = await params;
  return <AdminOrderView id={id} />;
}

export default function AdminOrderPage({ params }: PageProps<"/admin/orders/[id]">) {
  return (
    <Suspense fallback={<Spinner />}>
      <View params={params} />
    </Suspense>
  );
}
