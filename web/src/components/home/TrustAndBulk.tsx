import { ArrowRight, BadgeIndianRupee, Mail, MapPinned, Wallet } from "lucide-react";
import Link from "next/link";

const VALUES = [
  {
    icon: BadgeIndianRupee,
    title: "Know what you pay",
    text: "Every price includes GST, and delivery is shown before you check out: free over ₹499, ₹49 below.",
  },
  {
    icon: Wallet,
    title: "Pay your way",
    text: "UPI, cards and netbanking online, or Cash on Delivery for orders up to ₹2,000.",
  },
  {
    icon: MapPinned,
    title: "Delivered across India",
    text: "We ship to every state and union territory, with orders tracked from your account.",
  },
];

const SUPPORT_EMAIL = process.env.NEXT_PUBLIC_SUPPORT_EMAIL;

export function TrustStrip() {
  return (
    <section className="container-page py-16 md:py-20" aria-labelledby="why-title">
      <p className="eyebrow text-accent-ink">Why shoppers stay</p>
      <h2 id="why-title" className="h2 mt-2 max-w-xl">
        Simple promises we can keep
      </h2>
      <ul className="mt-10 grid divide-y divide-line border-y border-line md:grid-cols-3 md:divide-x md:divide-y-0">
        {VALUES.map(({ icon: Icon, title, text }) => (
          <li key={title} className="py-8 md:px-8 md:first:pl-0 md:last:pr-0">
            <Icon aria-hidden className="size-6 text-primary" strokeWidth={1.6} />
            <h3 className="mt-4 text-lg font-semibold">{title}</h3>
            <p className="mt-2 text-sm leading-6 text-fg-secondary">{text}</p>
          </li>
        ))}
      </ul>
    </section>
  );
}

export function BulkBanner() {
  return (
    <section id="bulk" className="container-page scroll-mt-24">
      <div className="on-inverse relative overflow-hidden rounded-3xl bg-inverse px-6 py-12 text-on-inverse md:px-14 md:py-16">
        <div aria-hidden className="absolute -top-24 -right-24 size-72 rounded-full border border-on-inverse/10" />
        <div aria-hidden className="absolute -right-8 -bottom-32 size-80 rounded-full border border-on-inverse/10" />
        <div className="relative max-w-2xl">
          <p className="eyebrow text-accent-on-inverse">Bulk orders</p>
          <h2 className="display mt-3 text-3xl leading-tight md:text-[2.5rem]">
            Stocking a café, shop or community kitchen?
          </h2>
          <p className="mt-4 text-on-inverse-muted md:text-lg">
            Larger packs carry a <strong className="text-on-inverse">Bulk save</strong> badge and work
            out cheaper per kilo. For quantities beyond the shop limit, write to us for a quote.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link href="/#catalog" className="btn min-h-12 bg-canvas px-6 text-primary hover:bg-surface">
              Shop larger packs <ArrowRight aria-hidden className="size-4" />
            </Link>
            {SUPPORT_EMAIL && (
              <a
                href={`mailto:${SUPPORT_EMAIL}?subject=${encodeURIComponent("Bulk order quote")}`}
                className="btn min-h-12 border border-on-inverse/40 px-6 text-on-inverse hover:bg-primary-hover"
              >
                <Mail aria-hidden className="size-4" /> Request a quote
              </a>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
