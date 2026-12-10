import type { Metadata } from "next";
import { Suspense } from "react";
import { ProductsTable } from "@/components/admin/ProductsTable";
import { Spinner } from "@/components/ui";
import type { ProductStatus } from "@/lib/types";

export const metadata: Metadata = { title: "Products" };

const STATUSES = ["draft", "active", "archived"];

async function Table({ searchParams }: Pick<PageProps<"/admin/products">, "searchParams">) {
  const status = (await searchParams).status;
  const initial = typeof status === "string" && STATUSES.includes(status) ? (status as ProductStatus) : "";
  return <ProductsTable initialStatus={initial} />;
}

export default function AdminProducts({ searchParams }: PageProps<"/admin/products">) {
  return (
    <Suspense fallback={<Spinner />}>
      <Table searchParams={searchParams} />
    </Suspense>
  );
}
