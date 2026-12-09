"use client";
// The simulated gateway page opens in a popup. It must be opened synchronously inside the
// click handler (or Chrome blocks it), then pointed at checkout_url once the API answers.
let current: Window | null = null;

export function openPaymentWindow(): Window | null {
  current = window.open("", "simulated-payment", "popup,width=480,height=720");
  if (current) {
    current.document.title = "Opening payment…";
    current.document.body.innerHTML =
      '<p style="font-family:system-ui;padding:24px">Opening the payment page…</p>';
  }
  return current;
}

export function pointPaymentWindow(url: string): boolean {
  if (!current || current.closed) return false;
  current.location.href = url;
  return true;
}

export function closePaymentWindow(): void {
  if (current && !current.closed) current.close();
  current = null;
}
