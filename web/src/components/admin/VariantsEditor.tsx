"use client";
import { useState, type FormEvent } from "react";
import { api, ApiError } from "@/lib/client/api";
import { formatINR, paiseToInput, parseRupees } from "@/lib/money";
import type { AdminProduct, AdminVariant } from "@/lib/types";
import { Alert } from "../ui";

/** Variants (pack sizes) with inline price/name/active editing and stock counts. */
export function VariantsEditor({
  product,
  onChange,
}: {
  product: AdminProduct;
  onChange: (p: AdminProduct) => void;
}) {
  return (
    <section className="card p-5 md:p-6">
      <h2 className="display text-xl">Pack sizes & stock</h2>
      <p className="mt-1 text-sm text-fg-secondary">
        Prices include GST. <strong>On hand</strong> is what is physically in stock;{" "}
        <strong>reserved</strong> is held by unpaid online orders.
      </p>
      {product.variants.length === 0 ? (
        <div className="mt-4">
          <Alert tone="info">No pack sizes yet. Add one below; the product stays hidden until it has one.</Alert>
        </div>
      ) : (
        <ul className="mt-4 divide-y divide-line">
          {product.variants.map((v) => (
            <VariantRow key={v.id} variant={v} onChange={onChange} />
          ))}
        </ul>
      )}
      <AddVariant productId={product.id} onChange={onChange} />
    </section>
  );
}

function VariantRow({ variant, onChange }: { variant: AdminVariant; onChange: (p: AdminProduct) => void }) {
  const [name, setName] = useState(variant.name);
  const [price, setPrice] = useState(paiseToInput(variant.price.amount));
  const [active, setActive] = useState(variant.is_active);
  const [onHand, setOnHand] = useState(String(variant.on_hand));
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<{ tone: "ok" | "error"; text: string } | null>(null);

  const priceAmount = parseRupees(price);
  const dirty = name !== variant.name || priceAmount !== variant.price.amount || active !== variant.is_active;
  const stockValue = Number(onHand);
  const stockValid = onHand.trim() !== "" && Number.isInteger(stockValue) && stockValue >= 0;

  async function run(fn: () => Promise<AdminProduct>, ok: string) {
    setBusy(true);
    setMessage(null);
    try {
      onChange(await fn());
      setMessage({ tone: "ok", text: ok });
    } catch (e) {
      setMessage({ tone: "error", text: e instanceof ApiError ? e.message : "Could not save." });
    } finally {
      setBusy(false);
    }
  }

  function saveDetails(e: FormEvent) {
    e.preventDefault();
    if (priceAmount === null) {
      setMessage({ tone: "error", text: "Enter a price in rupees, e.g. 189 or 189.50." });
      return;
    }
    const body: Record<string, unknown> = {};
    if (name !== variant.name) body.name = name;
    if (priceAmount !== variant.price.amount) body.price_amount = priceAmount;
    if (active !== variant.is_active) body.is_active = active;
    void run(() => api<AdminProduct>(`/admin/variants/${variant.id}`, { method: "PATCH", body }), "Saved.");
  }

  function saveStock(e: FormEvent) {
    e.preventDefault();
    void run(
      () => api<AdminProduct>(`/admin/variants/${variant.id}/stock`, { method: "PUT", body: { on_hand: stockValue } }),
      "Stock updated.",
    );
  }

  return (
    <li className="grid gap-4 py-4 lg:grid-cols-[1fr_auto]">
      <form onSubmit={saveDetails} className="grid gap-3 sm:grid-cols-[1fr_140px_auto_auto] sm:items-end">
        <div>
          <label className="label" htmlFor={`vn-${variant.id}`}>
            Name <span className="tabular text-xs text-fg-tertiary">· {variant.sku}</span>
          </label>
          <input id={`vn-${variant.id}`} className="input" maxLength={200} value={name} onChange={(e) => setName(e.target.value)} />
        </div>
        <div>
          <label className="label" htmlFor={`vp-${variant.id}`}>Price ₹</label>
          <input id={`vp-${variant.id}`} className="input tabular" inputMode="decimal" value={price} onChange={(e) => setPrice(e.target.value)} />
        </div>
        <label className="flex min-h-11 items-center gap-2 text-sm">
          <input type="checkbox" className="size-4" checked={active} onChange={(e) => setActive(e.target.checked)} />
          For sale
        </label>
        <button className="btn-secondary min-h-11" disabled={busy || !dirty}>
          Save
        </button>
      </form>
      <form onSubmit={saveStock} className="flex flex-wrap items-end gap-3 rounded-xl bg-raised p-3">
        <div className="w-28">
          <label className="label" htmlFor={`vs-${variant.id}`}>On hand</label>
          <input id={`vs-${variant.id}`} className="input tabular" inputMode="numeric" value={onHand} onChange={(e) => setOnHand(e.target.value)} />
        </div>
        <dl className="tabular flex gap-4 pb-2 text-sm">
          <div>
            <dt className="text-xs text-fg-tertiary">Reserved</dt>
            <dd>{variant.reserved}</dd>
          </div>
          <div>
            <dt className="text-xs text-fg-tertiary">Available</dt>
            <dd className={variant.available === 0 ? "font-semibold text-error" : ""}>{variant.available}</dd>
          </div>
        </dl>
        <button className="btn-primary min-h-11" disabled={busy || !stockValid || stockValue === variant.on_hand}>
          Set stock
        </button>
      </form>
      {message && (
        <div className="lg:col-span-2">
          <Alert tone={message.tone}>{message.text}</Alert>
        </div>
      )}
      <p className="sr-only">Current price {formatINR(variant.price.amount)}</p>
    </li>
  );
}

function AddVariant({ productId, onChange }: { productId: string; onChange: (p: AdminProduct) => void }) {
  const [sku, setSku] = useState("");
  const [name, setName] = useState("");
  const [price, setPrice] = useState("");
  const [onHand, setOnHand] = useState("0");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(e: FormEvent) {
    e.preventDefault();
    const amount = parseRupees(price);
    const stock = Number(onHand);
    if (amount === null) return setError("Enter a price in rupees, e.g. 189 or 189.50.");
    if (!Number.isInteger(stock) || stock < 0) return setError("Stock must be a whole number, 0 or more.");
    setBusy(true);
    setError(null);
    try {
      onChange(
        await api<AdminProduct>(`/admin/products/${productId}/variants`, {
          method: "POST",
          body: { sku: sku.trim().toUpperCase(), name, price_amount: amount, on_hand: stock, is_active: true },
        }),
      );
      setSku("");
      setName("");
      setPrice("");
      setOnHand("0");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not add the pack size.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="mt-6 border-t border-line pt-5">
      <h3 className="font-semibold">Add a pack size</h3>
      <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-[1fr_1fr_140px_120px_auto] lg:items-end">
        <div>
          <label className="label" htmlFor="nv-sku">SKU</label>
          <input id="nv-sku" className="input tabular uppercase" required pattern="[A-Za-z0-9][A-Za-z0-9._\-]{1,63}" placeholder="RICE-RED-1KG" value={sku} onChange={(e) => setSku(e.target.value)} />
        </div>
        <div>
          <label className="label" htmlFor="nv-name">Name</label>
          <input id="nv-name" className="input" required maxLength={200} placeholder="1 kg" value={name} onChange={(e) => setName(e.target.value)} />
        </div>
        <div>
          <label className="label" htmlFor="nv-price">Price ₹</label>
          <input id="nv-price" className="input tabular" required inputMode="decimal" value={price} onChange={(e) => setPrice(e.target.value)} />
        </div>
        <div>
          <label className="label" htmlFor="nv-stock">On hand</label>
          <input id="nv-stock" className="input tabular" inputMode="numeric" value={onHand} onChange={(e) => setOnHand(e.target.value)} />
        </div>
        <button className="btn-primary min-h-11" disabled={busy}>
          {busy ? "Adding…" : "Add"}
        </button>
      </div>
      {error && (
        <div className="mt-3">
          <Alert tone="error">{error}</Alert>
        </div>
      )}
    </form>
  );
}
