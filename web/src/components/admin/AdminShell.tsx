"use client";
import { LayoutDashboard, Package, ShieldAlert, ShoppingCart } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Suspense, useEffect, type ReactNode } from "react";
import { useStore } from "@/lib/client/store";
import { Spinner } from "../ui";

const NAV = [
  { href: "/admin", label: "Overview", icon: LayoutDashboard, exact: true },
  { href: "/admin/products", label: "Products & stock", icon: Package },
  { href: "/admin/orders", label: "Orders", icon: ShoppingCart },
];

/**
 * Guard + chrome for /admin. Signed-out users go to sign-in; signed-in customers see
 * "Access denied". The API enforces the same rule (403 `admin_required`).
 */
export function AdminShell({ children }: { children: ReactNode }) {
  return (
    <Suspense fallback={<Spinner />}>
      <Gate>{children}</Gate>
    </Suspense>
  );
}

function Gate({ children }: { children: ReactNode }) {
  const { user, ready } = useStore();
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (ready && !user) router.replace(`/sign-in?next=${encodeURIComponent(pathname)}`);
  }, [ready, user, router, pathname]);

  if (!ready || !user) return <Spinner />;
  if (user.role !== "admin") {
    return (
      <div className="mx-auto max-w-md py-16 text-center">
        <ShieldAlert aria-hidden className="mx-auto size-10 text-error" strokeWidth={1.5} />
        <h1 className="h1 mt-4">Access denied</h1>
        <p className="mt-2 text-fg-secondary">
          The admin panel is only for store admins. You are signed in as {user.email}.
        </p>
        <Link href="/" className="btn-primary mt-8">
          Back to the shop
        </Link>
      </div>
    );
  }

  return (
    <div className="grid gap-8 lg:grid-cols-[220px_1fr]">
      <nav aria-label="Admin" className="lg:sticky lg:top-24 lg:h-fit">
        <p className="eyebrow mb-3 text-accent-ink">Admin</p>
        <ul className="flex gap-2 overflow-x-auto lg:flex-col">
          {NAV.map(({ href, label, icon: Icon, exact }) => {
            const active = exact ? pathname === href : pathname.startsWith(href);
            return (
              <li key={href}>
                <Link
                  href={href}
                  aria-current={active ? "page" : undefined}
                  className={`flex min-h-11 items-center gap-2 rounded-xl px-3 text-sm font-medium whitespace-nowrap transition-colors duration-150 ${
                    active ? "bg-primary text-on-primary" : "text-fg-secondary hover:bg-surface hover:text-fg"
                  }`}
                >
                  <Icon aria-hidden className="size-4" />
                  {label}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
      <div className="min-w-0">{children}</div>
    </div>
  );
}
