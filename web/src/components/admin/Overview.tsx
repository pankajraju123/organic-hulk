"use client";
import { ArrowRight, Clock, PackageCheck, PackageX, Truck } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/client/api";
import type { AdminOrderList, AdminProductList } from "@/lib/types";
import { Spinner } from "../ui";

type Counts = { cod: number; paid: number; pending: number; lowStock: number; outOfStock: number };

const count = async (status: string) =>
  (await api<AdminOrderList>(`/admin/orders?limit=100&status=${status}`)).data.length;

/** What needs attention today. Counts cap at 100 (one page) – enough for a small shop. */
export function Overview() {
  const [counts, setCounts] = useState<Counts | null>(null);

  useEffect(() => {
    Promise.all([
      count("confirmed"),
      count("paid"),
      count("pending_payment"),
      api<AdminProductList>("/admin/products?limit=100&status=active"),
    ]).then(
      ([cod, paid, pending, products]) =>
        setCounts({
          cod,
          paid,
          pending,
          lowStock: products.data.filter((p) => p.available > 0 && p.available <= 5).length,
          outOfStock: products.data.filter((p) => p.available === 0).length,
        }),
      () => setCounts({ cod: 0, paid: 0, pending: 0, lowStock: 0, outOfStock: 0 }),
    );
  }, []);

  if (!counts) return <Spinner />;
  const cards = [
    { icon: Truck, label: "COD orders to deliver", value: counts.cod, href: "/admin/orders?status=confirmed" },
    { icon: PackageCheck, label: "Paid orders to deliver", value: counts.paid, href: "/admin/orders?status=paid" },
    { icon: Clock, label: "Awaiting online payment", value: counts.pending, href: "/admin/orders?status=pending_payment" },
    { icon: PackageX, label: "Active products out of / low on stock", value: `${counts.outOfStock} / ${counts.lowStock}`, href: "/admin/products?status=active" },
  ];
  return (
    <>
      <h1 className="h1">Overview</h1>
      <p className="mt-1 text-sm text-fg-secondary">What needs your attention.</p>
      <ul className="mt-6 grid gap-4 sm:grid-cols-2">
        {cards.map(({ icon: Icon, label, value, href }) => (
          <li key={label}>
            <Link href={href} className="card group flex items-center gap-4 p-5 transition-shadow duration-200 hover:shadow-e2">
              <span className="flex size-12 items-center justify-center rounded-full bg-raised text-primary">
                <Icon aria-hidden className="size-5" />
              </span>
              <span className="flex-1">
                <span className="tabular block text-2xl font-bold">{value}</span>
                <span className="text-sm text-fg-secondary">{label}</span>
              </span>
              <ArrowRight aria-hidden className="size-4 text-fg-tertiary transition-transform duration-150 group-hover:translate-x-0.5" />
            </Link>
          </li>
        ))}
      </ul>
    </>
  );
}
