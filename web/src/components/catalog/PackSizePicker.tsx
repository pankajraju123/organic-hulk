"use client";
import { formatINR } from "@/lib/money";
import type { VariantDetail } from "@/lib/types";

/** Pack-size / option pills; each shows its price. Out-of-stock options stay selectable. */
export function PackSizePicker({
  variants,
  selectedId,
  onSelect,
}: {
  variants: VariantDetail[];
  selectedId: string;
  onSelect: (id: string) => void;
}) {
  if (variants.length < 2) return null;
  return (
    <fieldset>
      <legend className="label">Pack size</legend>
      <div className="flex flex-wrap gap-2">
        {variants.map((v) => {
          const selected = v.id === selectedId;
          return (
            <button
              key={v.id}
              type="button"
              aria-pressed={selected}
              onClick={() => onSelect(v.id)}
              className={`tabular min-h-11 rounded-xl border px-4 py-2 text-left text-sm transition-colors duration-150 ${
                selected
                  ? "border-primary bg-primary text-on-primary"
                  : "border-line-strong bg-raised text-fg hover:border-fg"
              } ${v.in_stock ? "" : "opacity-60"}`}
            >
              <span className="block font-semibold">{v.name}</span>
              <span className={`block text-xs ${selected ? "text-on-primary/85" : "text-fg-secondary"}`}>
                {v.in_stock ? formatINR(v.price.amount) : "Out of stock"}
              </span>
            </button>
          );
        })}
      </div>
    </fieldset>
  );
}
