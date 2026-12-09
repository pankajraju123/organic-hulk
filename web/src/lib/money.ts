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

export function formatDateTime(iso: string): string {
  return new Date(iso).toLocaleString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}
