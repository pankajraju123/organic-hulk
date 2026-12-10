// Display-only formatting (docs/design-system.md §6). Maths always stays in integer paise.
const whole = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 });

/** 49900 → "₹499", 49950 → "₹499.50", 12345600 → "₹1,23,456". Never shows ".00". */
export function formatINR(paise: number): string {
  const sign = paise < 0 ? "-" : "";
  const abs = Math.abs(paise);
  const rupees = Math.floor(abs / 100);
  const rest = abs % 100;
  return `${sign}₹${whole.format(rupees)}${rest ? `.${String(rest).padStart(2, "0")}` : ""}`;
}

export function formatRate(bps: number): string {
  return `${bps / 100}%`;
}

/** Admin input "189" / "189.5" / "1,899.50" → paise (integer), or null if not a valid amount.
 *  Parsed as text so no floating-point rounding can creep in. */
export function parseRupees(input: string): number | null {
  const m = input.trim().replace(/[₹,\s]/g, "").match(/^(\d{1,9})(?:\.(\d{1,2}))?$/);
  if (!m) return null;
  return Number(m[1]) * 100 + Number((m[2] ?? "").padEnd(2, "0"));
}

/** paise → "189" or "189.50" for an editable input. */
export function paiseToInput(paise: number): string {
  const rest = paise % 100;
  return `${Math.floor(paise / 100)}${rest ? `.${String(rest).padStart(2, "0")}` : ""}`;
}

/** "18" / "0.25" → basis points (1800 / 25), or null. */
export function parsePercent(input: string): number | null {
  const m = input.trim().replace("%", "").match(/^(\d{1,3})(?:\.(\d{1,2}))?$/);
  if (!m) return null;
  const bps = Number(m[1]) * 100 + Number((m[2] ?? "").padEnd(2, "0"));
  return bps <= 10000 ? bps : null;
}

export function formatDateTime(iso: string): string {
  return new Date(iso).toLocaleString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}
