"use client";
import Link from "next/link";
import { BRAND_NAME } from "@/lib/brand";
import { useStore } from "@/lib/client/store";

export function Footer() {
  const { categories } = useStore();
  const heading = "eyebrow mb-4 text-on-inverse";
  const link = "text-sm text-on-footer-muted transition-colors duration-150 hover:text-on-inverse";
  return (
    <footer className="on-inverse mt-24 bg-footer text-on-inverse">
      <div className="container-page grid gap-10 py-16 sm:grid-cols-2 lg:grid-cols-[1.4fr_1fr_1fr_1fr]">
        <div>
          <p className="display text-2xl">{BRAND_NAME}</p>
          <p className="mt-3 max-w-xs text-sm leading-6 text-on-footer-muted">
            Unpolished grains, cold-pressed oils, raw honey and handwoven goods from small Indian
            producers, delivered to your door.
          </p>
        </div>
        <div>
          <p className={heading}>Shop</p>
          <ul className="space-y-2.5">
            {categories.map((c) => (
              <li key={c.slug}>
                <Link href={`/?category=${c.slug}#catalog`} className={link}>
                  {c.name}
                </Link>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <p className={heading}>Your account</p>
          <ul className="space-y-2.5">
            <li>
              <Link href="/orders" className={link}>Orders</Link>
            </li>
            <li>
              <Link href="/addresses" className={link}>Addresses</Link>
            </li>
            <li>
              <Link href="/cart" className={link}>Cart</Link>
            </li>
            <li>
              <Link href="/#bulk" className={link}>Bulk orders</Link>
            </li>
          </ul>
        </div>
        <div>
          <p className={heading}>Good to know</p>
          <ul className="space-y-2.5 text-sm text-on-footer-muted">
            <li>Free delivery over ₹499; ₹49 below</li>
            <li>Cash on Delivery up to ₹2,000</li>
            <li>All prices include GST</li>
            <li>Sign in with a one-time email code</li>
          </ul>
        </div>
      </div>
      <div className="border-t border-on-inverse/10">
        <p className="container-page py-5 text-xs text-on-footer-muted">
          © {BRAND_NAME}. Made in India.
        </p>
      </div>
    </footer>
  );
}
