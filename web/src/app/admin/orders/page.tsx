import type { Metadata } from "next";
import { Suspense } from "react";
import { ORDER_FILTERS, OrdersTable } from "@/components/admin/OrdersTable";
import { Spinner } from "@/components/ui";
import type { OrderStatus } from "@/lib/types";

export const metadata: Metadata = { title: "Orders" };

async function Table({ searchParams }: Pick<PageProps<"/admin/orders">, "searchParams">) {
  const status = (await searchParams).status;
  const known = ORDER_FILTERS.some((f) => f.value === status);
  return <OrdersTable initialStatus={known ? (status as OrderStatus) : ""} />;
}

export default function AdminOrders({ searchParams }: PageProps<"/admin/orders">) {
  return (
    <Suspense fallback={<Spinner />}>
      <Table searchParams={searchParams} />
    </Suspense>
  );
}
