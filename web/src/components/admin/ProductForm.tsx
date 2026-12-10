"use client";
import { Plus, Trash2 } from "lucide-react";
import { useState, type FormEvent } from "react";
import { BADGE_LABEL } from "@/lib/catalog-ui";
import { api, ApiError } from "@/lib/client/api";
import { useStore } from "@/lib/client/store";
import { paiseToInput, parsePercent, parseRupees } from "@/lib/money";
import type { AdminProduct, AdminProductCreate, Badge, ProductStatus } from "@/lib/types";
import { Alert } from "../ui";

type Spec = { label: string; value: string };
type Form = {
  slug: string;
  title: string;
  description: string;
  status: ProductStatus;
  hsn_code: string;
  gst_rate: string; // percent
  slab_threshold: string; // rupees
  slab_rate: string; // percent
  category_slug: string;
  short_note: string;
  unit_label: string;
  badges: Badge[];
  tags: string;
  specs: Spec[];
  featured_rank: string;
};

const BADGES = Object.keys(BADGE_LABEL) as Badge[];

function fromProduct(p: AdminProduct | null): Form {
  return {
    slug: p?.slug ?? "",
    title: p?.title ?? "",
    description: p?.description ?? "",
    status: p?.status ?? "draft",
    hsn_code: p?.hsn_code ?? "",
    gst_rate: p ? String(p.gst_rate_bps / 100) : "5",
    slab_threshold: p?.gst_slab_threshold_amount ? paiseToInput(p.gst_slab_threshold_amount) : "",
    slab_rate: p?.gst_rate_above_slab_bps != null ? String(p.gst_rate_above_slab_bps / 100) : "",
    category_slug: p?.category?.slug ?? "",
    short_note: p?.short_note ?? "",
    unit_label: p?.unit_label ?? "pack",
    badges: p?.badges ?? [],
    tags: (p?.tags ?? []).join(", "),
    specs: p?.specs ?? [],
    featured_rank: String(p?.featured_rank ?? 0),
  };
}

export function slugify(title: string): string {
  return title
    .toLowerCase()
    .normalize("NFKD")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 200);
}

/** Create (product = null) or edit a product's fields. Variants and stock are edited below it. */
export function ProductForm({
  product,
  onSaved,
}: {
  product: AdminProduct | null;
  onSaved: (p: AdminProduct) => void;
}) {
  const { categories } = useStore();
  const [form, setForm] = useState<Form>(() => fromProduct(product));
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  const [busy, setBusy] = useState(false);

  const set = <K extends keyof Form>(key: K, value: Form[K]) => {
    setSaved(false);
    setForm((f) => ({ ...f, [key]: value }));
  };

  function build(): AdminProductCreate | null {
    const local: Record<string, string> = {};
    const gst = parsePercent(form.gst_rate);
    if (gst === null) local.gst_rate_bps = "Enter a GST rate such as 5, 12 or 18.";
    const hasSlab = form.slab_threshold.trim() !== "" || form.slab_rate.trim() !== "";
    const threshold = hasSlab ? parseRupees(form.slab_threshold) : null;
    const above = hasSlab ? parsePercent(form.slab_rate) : null;
    if (hasSlab && (threshold === null || above === null || threshold === 0)) {
      local.gst_slab_threshold_amount = "Fill both slab fields (threshold in ₹ and the rate above it), or leave both empty.";
    }
    const rank = Number(form.featured_rank);
    if (!Number.isInteger(rank) || rank < 0) local.featured_rank = "Use a whole number, 0 or more.";
    setErrors(local);
    if (Object.keys(local).length) return null;
    const tags = form.tags.split(",").map((t) => t.trim()).filter(Boolean);
    return {
      slug: form.slug.trim(),
      title: form.title,
      description: form.description.trim() || null,
      status: form.status,
      hsn_code: form.hsn_code.trim() || null,
      gst_rate_bps: gst!,
      gst_slab_threshold_amount: threshold,
      gst_rate_above_slab_bps: above,
      category_slug: form.category_slug || null,
      short_note: form.short_note.trim() || null,
      unit_label: form.unit_label.trim() || "pack",
      badges: form.badges,
      tags: [...new Set(tags)],
      specs: form.specs.filter((s) => s.label.trim() && s.value.trim()),
      featured_rank: rank,
    };
  }

  async function submit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    const body = build();
    if (!body) return;
    setBusy(true);
    try {
      const saved = product
        ? await api<AdminProduct>(`/admin/products/${product.id}`, { method: "PATCH", body })
        : await api<AdminProduct>("/admin/products", { method: "POST", body });
      setSaved(true);
      onSaved(saved);
    } catch (err) {
      if (err instanceof ApiError) {
        setErrors(err.fieldErrors());
        setError(err.message);
      } else setError("Could not save the product.");
    } finally {
      setBusy(false);
    }
  }

  const field = (key: keyof Form | string, label: string, input: React.ReactNode, hint?: string) => (
    <div>
      <label className="label" htmlFor={`pf-${key}`}>
        {label}
      </label>
      {input}
      {hint && !errors[key] && <p className="mt-1 text-xs text-fg-tertiary">{hint}</p>}
      {errors[key] && <p className="mt-1 text-xs text-error">{errors[key]}</p>}
    </div>
  );

  return (
    <form onSubmit={submit} className="card space-y-6 p-5 md:p-6">
      <div className="grid gap-4 md:grid-cols-2">
        {field(
          "title",
          "Title",
          <input
            id="pf-title"
            className="input"
            required
            maxLength={300}
            value={form.title}
            onChange={(e) => {
              const title = e.target.value;
              setForm((f) => ({
                ...f,
                title,
                // Suggest a slug while creating, until the admin edits it.
                slug: !product && (f.slug === "" || f.slug === slugify(f.title)) ? slugify(title) : f.slug,
              }));
            }}
          />,
        )}
        {field(
          "slug",
          "URL slug",
          <input
            id="pf-slug"
            className="input"
            required
            pattern="[a-z0-9]+(-[a-z0-9]+)*"
            value={form.slug}
            onChange={(e) => set("slug", e.target.value)}
          />,
          "Lowercase words joined by hyphens; used in /products/<slug>.",
        )}
        {field(
          "status",
          "Status",
          <select id="pf-status" className="input" value={form.status} onChange={(e) => set("status", e.target.value as ProductStatus)}>
            <option value="draft">Draft (hidden)</option>
            <option value="active">Active (visible in the shop)</option>
            <option value="archived">Archived (hidden)</option>
          </select>,
          "A product shows in the shop only when active and it has an active variant.",
        )}
        {field(
          "category_slug",
          "Category",
          <select id="pf-category_slug" className="input" value={form.category_slug} onChange={(e) => set("category_slug", e.target.value)}>
            <option value="">None</option>
            {categories.map((c) => (
              <option key={c.slug} value={c.slug}>
                {c.name}
              </option>
            ))}
          </select>,
        )}
        <div className="md:col-span-2">
          {field(
            "short_note",
            "One-line note (optional)",
            <input id="pf-short_note" className="input" maxLength={160} value={form.short_note} onChange={(e) => set("short_note", e.target.value)} />,
            "Shown under the title on product cards.",
          )}
        </div>
        <div className="md:col-span-2">
          {field(
            "description",
            "Description (optional)",
            <textarea id="pf-description" className="input min-h-28 py-2" maxLength={5000} value={form.description} onChange={(e) => set("description", e.target.value)} />,
          )}
        </div>
      </div>

      <fieldset className="grid gap-4 border-t border-line pt-6 md:grid-cols-3">
        <legend className="eyebrow mb-2 text-fg-tertiary">GST (prices include GST)</legend>
        {field(
          "gst_rate_bps",
          "GST rate %",
          <input id="pf-gst_rate_bps" className="input tabular" inputMode="decimal" required value={form.gst_rate} onChange={(e) => set("gst_rate", e.target.value)} />,
          "e.g. 5, 12 or 18. Check rates with your CA.",
        )}
        {field(
          "hsn_code",
          "HSN code (optional)",
          <input id="pf-hsn_code" className="input tabular" inputMode="numeric" pattern="[0-9]{4,8}" value={form.hsn_code} onChange={(e) => set("hsn_code", e.target.value)} />,
        )}
        <div />
        {field(
          "gst_slab_threshold_amount",
          "Slab threshold ₹ (optional)",
          <input id="pf-gst_slab_threshold_amount" className="input tabular" inputMode="decimal" value={form.slab_threshold} onChange={(e) => set("slab_threshold", e.target.value)} />,
          "Apparel style: taxable value per piece above this uses the rate on the right.",
        )}
        {field(
          "gst_rate_above_slab_bps",
          "Rate above slab %",
          <input id="pf-gst_rate_above_slab_bps" className="input tabular" inputMode="decimal" value={form.slab_rate} onChange={(e) => set("slab_rate", e.target.value)} />,
        )}
      </fieldset>

      <fieldset className="grid gap-4 border-t border-line pt-6 md:grid-cols-3">
        <legend className="eyebrow mb-2 text-fg-tertiary">Merchandising</legend>
        {field(
          "unit_label",
          "Unit label",
          <input id="pf-unit_label" className="input" maxLength={20} value={form.unit_label} onChange={(e) => set("unit_label", e.target.value)} />,
          "Price suffix: ₹189 / bag",
        )}
        {field(
          "featured_rank",
          "Featured rank",
          <input id="pf-featured_rank" className="input tabular" inputMode="numeric" value={form.featured_rank} onChange={(e) => set("featured_rank", e.target.value)} />,
          "Higher shows first under “Featured”.",
        )}
        {field(
          "tags",
          "Highlights (comma-separated)",
          <input id="pf-tags" className="input" value={form.tags} onChange={(e) => set("tags", e.target.value)} />,
          "e.g. Unpolished, Aged 2 years",
        )}
        <div className="md:col-span-3">
          <p className="label">Badges</p>
          <div className="flex flex-wrap gap-3">
            {BADGES.map((b) => (
              <label key={b} className="flex min-h-11 items-center gap-2 rounded-xl border border-line bg-raised px-3 text-sm">
                <input
                  type="checkbox"
                  className="size-4"
                  checked={form.badges.includes(b)}
                  onChange={(e) => set("badges", e.target.checked ? [...form.badges, b] : form.badges.filter((x) => x !== b))}
                />
                {BADGE_LABEL[b]}
              </label>
            ))}
          </div>
        </div>
      </fieldset>

      <fieldset className="border-t border-line pt-6">
        <legend className="eyebrow mb-3 text-fg-tertiary">Specifications</legend>
        <div className="space-y-2">
          {form.specs.map((s, i) => (
            <div key={i} className="flex gap-2">
              <input
                aria-label={`Spec ${i + 1} label`}
                className="input"
                placeholder="Label (e.g. Shelf life)"
                maxLength={60}
                value={s.label}
                onChange={(e) => set("specs", form.specs.map((x, j) => (j === i ? { ...x, label: e.target.value } : x)))}
              />
              <input
                aria-label={`Spec ${i + 1} value`}
                className="input"
                placeholder="Value (e.g. 12 months)"
                maxLength={200}
                value={s.value}
                onChange={(e) => set("specs", form.specs.map((x, j) => (j === i ? { ...x, value: e.target.value } : x)))}
              />
              <button
                type="button"
                aria-label={`Remove spec ${i + 1}`}
                className="flex size-11 shrink-0 items-center justify-center rounded-xl text-fg-tertiary hover:bg-error-bg hover:text-error"
                onClick={() => set("specs", form.specs.filter((_, j) => j !== i))}
              >
                <Trash2 aria-hidden className="size-4" />
              </button>
            </div>
          ))}
        </div>
        {form.specs.length < 20 && (
          <button type="button" className="btn-text mt-2 text-sm" onClick={() => set("specs", [...form.specs, { label: "", value: "" }])}>
            <Plus aria-hidden className="size-4" /> Add spec row
          </button>
        )}
      </fieldset>

      {error && <Alert tone="error">{error}</Alert>}
      {saved && <Alert tone="ok">Saved.</Alert>}
      <div className="flex gap-3">
        <button className="btn-primary" disabled={busy}>
          {busy ? "Saving…" : product ? "Save changes" : "Create product"}
        </button>
      </div>
    </form>
  );
}
