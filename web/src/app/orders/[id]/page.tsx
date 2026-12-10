import type { Metadata } from "next";
import { Suspense } from "react";
import { OrderDetail } from "@/components/OrderDetail";
import { RequireAuth } from "@/components/RequireAuth";
import { Spinner } from "@/components/ui";

export const metadata: Metadata = { title: "Order" };

async function Detail({
  params,
  searchParams,
}: Pick<PageProps<"/orders/[id]">, "params" | "searchParams">) {
  const [{ id }, query] = await Promise.all([params, searchParams]);
  return <OrderDetail id={id} justPlaced={query.placed === "1"} />;
}

export default function OrderPage({ params, searchParams }: PageProps<"/orders/[id]">) {
  return (
    <div className="container-page py-8 md:py-12">
      <RequireAuth>
        <Suspense fallback={<Spinner />}>
          <Detail params={params} searchParams={searchParams} />
        </Suspense>
      </RequireAuth>
    </div>
  );
}
