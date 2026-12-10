import type { Metadata } from "next";
import { Suspense } from "react";
import { ProductEditor } from "@/components/admin/ProductEditor";
import { Spinner } from "@/components/ui";

export const metadata: Metadata = { title: "Edit product" };

async function Editor({ params }: Pick<PageProps<"/admin/products/[id]">, "params">) {
  const { id } = await params;
  return <ProductEditor id={id} />;
}

export default function AdminEditProduct({ params }: PageProps<"/admin/products/[id]">) {
  return (
    <Suspense fallback={<Spinner />}>
      <Editor params={params} />
    </Suspense>
  );
}
