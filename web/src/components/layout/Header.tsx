"use client";
import { LogOut, Menu, Package, ShieldCheck, ShoppingBag, Truck, User, X } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { BRAND_NAME } from "@/lib/brand";
import { CategoryIcon } from "@/lib/catalog-ui";
import { useStore } from "@/lib/client/store";
import { SearchBox } from "./SearchBox";

const NAV_LIMIT = 5;

function BrandMark() {
  return (
    <Link href="/" className="flex min-h-11 shrink-0 items-center gap-2">
      <span aria-hidden className="flex size-8 items-center justify-center rounded-full bg-primary text-on-primary">
        <svg viewBox="0 0 24 24" className="size-[18px]" fill="none" stroke="currentColor" strokeWidth="1.8">
          <path d="M12 21c0-6 3-10 8-12-1 6-4 10-8 12Zm0 0c0-5-2.5-8.5-7-10 .8 5 3.3 8.4 7 10Z" strokeLinejoin="round" />
        </svg>
      </span>
      <span className="display text-xl leading-none text-fg">{BRAND_NAME}</span>
    </Link>
  );
}

export function Header() {
  const { user, ready, cart, categories, setCartOpen, signOut } = useStore();
  const router = useRouter();
  const [menuOpen, setMenuOpen] = useState(false);
  const count = cart?.item_count ?? 0;

  useEffect(() => {
    if (!menuOpen) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setMenuOpen(false);
    document.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
    };
  }, [menuOpen]);

  const navLink =
    "flex min-h-11 items-center rounded-full px-3 text-sm font-medium text-fg-secondary transition-colors duration-150 hover:bg-surface hover:text-fg";

  return (
    <>
      <div className="on-inverse bg-inverse text-on-inverse">
        <div className="container-page flex min-h-9 items-center justify-center gap-x-6 text-xs sm:justify-between">
          <p className="flex items-center gap-2">
            <Truck aria-hidden className="size-3.5 text-accent-on-inverse" />
            <span>
              Free delivery on orders over <strong className="tabular">₹499</strong>
              <span className="hidden sm:inline"> · Doorstep delivery across India</span>
            </span>
          </p>
          <p className="hidden text-on-inverse-muted md:block">
            Cash on Delivery up to ₹2,000 · Prices include GST
          </p>
        </div>
      </div>

      <header className="sticky top-0 z-40 border-b border-line bg-canvas/90 backdrop-blur-md">
        <div className="container-page flex min-h-16 items-center gap-3 lg:gap-6">
          <button
            type="button"
            className="-ml-2 flex size-11 items-center justify-center rounded-full hover:bg-surface lg:hidden"
            aria-label="Open menu"
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen(true)}
          >
            <Menu aria-hidden className="size-5" />
          </button>
          <BrandMark />
          <nav aria-label="Categories" className="hidden items-center lg:flex">
            {categories.slice(0, NAV_LIMIT).map((c) => (
              <Link key={c.slug} href={`/?category=${c.slug}#catalog`} className={navLink}>
                {c.name}
              </Link>
            ))}
            <Link href="/#bulk" className={navLink}>
              Bulk orders
            </Link>
          </nav>
          <div className="ml-auto hidden w-full max-w-xs md:block xl:max-w-sm">
            <SearchBox />
          </div>
          <div className="ml-auto flex items-center gap-1 md:ml-0">
            {ready &&
              (user ? (
                <>
                  <Link href="/orders" className="hidden min-h-11 items-center gap-1.5 rounded-full px-3 text-sm font-medium hover:bg-surface sm:flex">
                    <Package aria-hidden className="size-4" />
                    Orders
                  </Link>
                  {user.role === "admin" && (
                    <Link href="/admin" className="hidden min-h-11 items-center gap-1.5 rounded-full px-3 text-sm font-medium text-primary hover:bg-surface sm:flex">
                      <ShieldCheck aria-hidden className="size-4" />
                      Admin
                    </Link>
                  )}
                  <button
                    type="button"
                    title={`Sign out (${user.email ?? ""})`}
                    aria-label="Sign out"
                    className="hidden size-11 items-center justify-center rounded-full text-fg-secondary hover:bg-surface hover:text-fg lg:flex"
                    onClick={async () => {
                      await signOut();
                      router.push("/");
                    }}
                  >
                    <LogOut aria-hidden className="size-4" />
                  </button>
                </>
              ) : (
                <Link href="/sign-in" className="flex min-h-11 items-center gap-1.5 rounded-full px-3 text-sm font-medium hover:bg-surface">
                  <User aria-hidden className="size-4" />
                  Sign in
                </Link>
              ))}
            <button
              type="button"
              onClick={() => setCartOpen(true)}
              className="relative flex min-h-11 items-center gap-2 rounded-full bg-primary px-4 text-sm font-semibold text-on-primary transition-colors duration-150 hover:bg-primary-hover"
              aria-label={`Open cart, ${count} item${count === 1 ? "" : "s"}`}
            >
              <ShoppingBag aria-hidden className="size-4" />
              <span className="hidden sm:inline">Cart</span>
              <span className="tabular flex min-w-6 items-center justify-center rounded-full bg-canvas px-1.5 text-xs font-bold text-primary">
                {count}
              </span>
            </button>
          </div>
        </div>
      </header>

      {/* Mobile drawer */}
      <div
        className={`fixed inset-0 z-50 lg:hidden ${menuOpen ? "" : "pointer-events-none"}`}
        aria-hidden={!menuOpen}
      >
        <div
          className={`absolute inset-0 bg-fg/40 transition-opacity duration-200 ${menuOpen ? "opacity-100" : "opacity-0"}`}
          onClick={() => setMenuOpen(false)}
        />
        <nav
          aria-label="Menu"
          inert={!menuOpen}
          className={`absolute inset-y-0 left-0 flex w-[min(22rem,88vw)] flex-col bg-canvas shadow-e3 transition-transform duration-[250ms] ease-(--ease-standard) ${menuOpen ? "translate-x-0" : "-translate-x-full"}`}
        >
          <div className="flex items-center justify-between border-b border-line px-4 py-3">
            <BrandMark />
            <button
              type="button"
              className="flex size-11 items-center justify-center rounded-full hover:bg-surface"
              aria-label="Close menu"
              onClick={() => setMenuOpen(false)}
            >
              <X aria-hidden className="size-5" />
            </button>
          </div>
          <div className="flex-1 overflow-y-auto p-4">
            {menuOpen && <SearchBox onNavigate={() => setMenuOpen(false)} />}
            <p className="eyebrow mt-6 mb-2 text-fg-tertiary">Shop by category</p>
            <ul className="space-y-1">
              {categories.map((c) => (
                  <li key={c.slug}>
                    <Link
                      href={`/?category=${c.slug}#catalog`}
                      onClick={() => setMenuOpen(false)}
                      className="flex min-h-12 items-center gap-3 rounded-xl px-3 hover:bg-surface"
                    >
                      <CategoryIcon slug={c.slug} className="size-5 text-primary" />
                      <span className="flex-1 font-medium">{c.name}</span>
                      <span className="tabular text-xs text-fg-tertiary">{c.product_count}</span>
                    </Link>
                  </li>
              ))}
              <li>
                <Link href="/#bulk" onClick={() => setMenuOpen(false)} className="flex min-h-12 items-center gap-3 rounded-xl px-3 font-medium hover:bg-surface">
                  <Package aria-hidden className="size-5 text-primary" />
                  Bulk orders
                </Link>
              </li>
            </ul>
            <p className="eyebrow mt-6 mb-2 text-fg-tertiary">Account</p>
            <ul className="space-y-1">
              {user ? (
                <>
                  <li>
                    <Link href="/orders" onClick={() => setMenuOpen(false)} className="flex min-h-12 items-center rounded-xl px-3 hover:bg-surface">
                      Orders
                    </Link>
                  </li>
                  <li>
                    <Link href="/addresses" onClick={() => setMenuOpen(false)} className="flex min-h-12 items-center rounded-xl px-3 hover:bg-surface">
                      Addresses
                    </Link>
                  </li>
                  {user.role === "admin" && (
                    <li>
                      <Link href="/admin" onClick={() => setMenuOpen(false)} className="flex min-h-12 items-center gap-2 rounded-xl px-3 font-medium text-primary hover:bg-surface">
                        <ShieldCheck aria-hidden className="size-4" /> Admin panel
                      </Link>
                    </li>
                  )}
                  <li>
                    <button
                      type="button"
                      className="flex min-h-12 w-full items-center rounded-xl px-3 text-left hover:bg-surface"
                      onClick={async () => {
                        setMenuOpen(false);
                        await signOut();
                        router.push("/");
                      }}
                    >
                      Sign out <span className="ml-2 truncate text-sm text-fg-tertiary">{user.email}</span>
                    </button>
                  </li>
                </>
              ) : (
                <li>
                  <Link href="/sign-in" onClick={() => setMenuOpen(false)} className="flex min-h-12 items-center rounded-xl px-3 hover:bg-surface">
                    Sign in
                  </Link>
                </li>
              )}
            </ul>
          </div>
        </nav>
      </div>
    </>
  );
}
