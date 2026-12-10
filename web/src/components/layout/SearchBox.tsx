"use client";
import { Search } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useId, useRef, useState } from "react";
import { api } from "@/lib/client/api";
import { formatINR } from "@/lib/money";
import type { ProductList, ProductListItem } from "@/lib/types";
import { ProductImage } from "../ui";

const DEBOUNCE_MS = 200;

/** Combobox: type to preview up to 5 products; ↑/↓ to move, Enter to open, Esc to close. */
export function SearchBox({ onNavigate, autoFocus = false }: { onNavigate?: () => void; autoFocus?: boolean }) {
  const router = useRouter();
  const listId = useId();
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<ProductListItem[]>([]);
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(-1);
  const boxRef = useRef<HTMLDivElement>(null);

  const term = query.trim();
  useEffect(() => {
    if (!term) return;
    const timer = setTimeout(() => {
      api<ProductList>(`/products?limit=5&q=${encodeURIComponent(term)}`).then(
        (r) => {
          setResults(r.data);
          setActive(-1);
        },
        () => setResults([]),
      );
    }, DEBOUNCE_MS);
    return () => clearTimeout(timer);
  }, [term]);

  useEffect(() => {
    const close = (e: MouseEvent) => {
      if (!boxRef.current?.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, []);

  const shown = term ? results : [];

  function go(href: string) {
    setOpen(false);
    setQuery("");
    onNavigate?.();
    router.push(href);
  }

  function onKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === "ArrowDown" && shown.length) {
      e.preventDefault();
      setOpen(true);
      setActive((i) => (i + 1) % shown.length);
    } else if (e.key === "ArrowUp" && shown.length) {
      e.preventDefault();
      setActive((i) => (i <= 0 ? shown.length - 1 : i - 1));
    } else if (e.key === "Escape") {
      setOpen(false);
    } else if (e.key === "Enter" && term) {
      e.preventDefault();
      go(active >= 0 && shown[active] ? `/products/${shown[active].slug}` : `/?q=${encodeURIComponent(term)}#catalog`);
    }
  }

  return (
    <div ref={boxRef} className="relative w-full">
      <label htmlFor={`${listId}-input`} className="sr-only">
        Search products
      </label>
      <Search aria-hidden className="pointer-events-none absolute top-1/2 left-3.5 size-4 -translate-y-1/2 text-fg-tertiary" />
      <input
        id={`${listId}-input`}
        type="search"
        role="combobox"
        aria-expanded={open && term.length > 0}
        aria-controls={listId}
        aria-autocomplete="list"
        aria-activedescendant={active >= 0 ? `${listId}-${active}` : undefined}
        autoComplete="off"
        autoFocus={autoFocus}
        placeholder="Search rice, ghee, honey…"
        value={query}
        onChange={(e) => {
          setQuery(e.target.value);
          setOpen(true);
        }}
        onFocus={() => setOpen(true)}
        onKeyDown={onKeyDown}
        className="input min-h-10 rounded-full bg-raised pl-10 text-[15px]"
      />
      {open && term && (
        <div className="absolute top-full right-0 left-0 z-30 mt-2 overflow-hidden rounded-2xl border border-line bg-raised shadow-e2">
          <ul id={listId} role="listbox" aria-label="Product suggestions">
            {shown.map((p, i) => (
              <li
                key={p.id}
                id={`${listId}-${i}`}
                role="option"
                aria-selected={i === active}
                onMouseEnter={() => setActive(i)}
                onMouseDown={(e) => {
                  e.preventDefault();
                  go(`/products/${p.slug}`);
                }}
                className={`flex cursor-pointer items-center gap-3 px-3 py-2.5 ${i === active ? "bg-surface" : ""}`}
              >
                <div className="w-10 shrink-0">
                  <ProductImage image={p.image} title={p.title} categorySlug={p.category?.slug} sizes="40px" aspect="aspect-square" rounded="rounded-lg" />
                </div>
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-medium">{p.title}</p>
                  <p className="truncate text-xs text-fg-secondary">{p.category?.name ?? p.short_note}</p>
                </div>
                <span className="tabular text-sm font-semibold">{formatINR(p.min_price.amount)}</span>
              </li>
            ))}
          </ul>
          <button
            type="button"
            onMouseDown={(e) => {
              e.preventDefault();
              go(`/?q=${encodeURIComponent(term)}#catalog`);
            }}
            className="w-full border-t border-line px-3 py-2.5 text-left text-sm font-medium text-link hover:bg-surface"
          >
            {shown.length ? `See all results for “${term}”` : `No quick matches. Search all for “${term}”`}
          </button>
        </div>
      )}
    </div>
  );
}
