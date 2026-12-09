"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { BRAND_NAME } from "@/lib/brand";
import { useStore } from "@/lib/client/store";

export function Header() {
  const { user, ready, cart, signOut } = useStore();
  const router = useRouter();
  const count = cart?.item_count ?? 0;
  const link = "flex min-h-12 items-center px-2 text-sm font-medium text-fg-secondary hover:text-fg";

  return (
    <header className="sticky top-0 z-10 border-b border-line bg-surface shadow-e1">
      <nav className="mx-auto flex max-w-[1200px] items-center gap-2 px-4 md:px-8">
        <Link href="/" className="mr-auto flex min-h-12 items-center text-lg font-bold text-primary">
          {BRAND_NAME}
        </Link>
        <Link href="/" className={link}>
          Products
        </Link>
        {user && (
          <>
            <Link href="/orders" className={link}>
              Orders
            </Link>
            <Link href="/addresses" className={link}>
              Addresses
            </Link>
          </>
        )}
        <Link href="/cart" className={link} aria-label={`Cart, ${count} items`}>
          Cart
          {count > 0 && (
            <span className="tabular ml-1 rounded-full bg-accent px-2 text-xs font-bold text-on-accent">
              {count}
            </span>
          )}
        </Link>
        {ready &&
          (user ? (
            <div className="flex items-center gap-1">
              <span className="hidden max-w-48 truncate text-sm text-fg-tertiary sm:inline" title={user.email ?? ""}>
                {user.email}
              </span>
              <button
                type="button"
                className="btn-text text-sm"
                onClick={async () => {
                  await signOut();
                  router.push("/");
                }}
              >
                Sign out
              </button>
            </div>
          ) : (
            <Link href="/sign-in" className="btn-primary min-h-10 px-4 text-sm">
              Sign in
            </Link>
          ))}
      </nav>
    </header>
  );
}
