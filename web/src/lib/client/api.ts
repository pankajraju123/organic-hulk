"use client";
// Browser → BFF (/api/v1/*, same origin). Errors keep the API envelope (SOT §4).
import type { ErrorBody, ErrorDetail } from "@/lib/types";

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
    readonly details: ErrorDetail[] = [],
  ) {
    super(message);
  }

  /** Per-field messages from a 422 (`details[].field` → first message). */
  fieldErrors(): Record<string, string> {
    const out: Record<string, string> = {};
    for (const d of this.details) {
      const field = d.field ?? "";
      const meta = (d.meta ?? {}) as { message?: string };
      if (field && !out[field]) out[field] = meta.message ?? d.issue;
    }
    return out;
  }
}

type Options = {
  method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  body?: unknown;
  idempotencyKey?: string;
};

async function request<T>(url: string, { method = "GET", body, idempotencyKey }: Options) {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (idempotencyKey) headers["Idempotency-Key"] = idempotencyKey;
  let res: Response;
  try {
    res = await fetch(url, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      cache: "no-store",
    });
  } catch {
    throw new ApiError(0, "network_error", "Can't reach the server. Is it running?");
  }
  if (res.status === 204) return undefined as T;
  const text = await res.text();
  const data = text ? JSON.parse(text) : undefined;
  if (!res.ok) {
    const err = (data as { error?: ErrorBody } | undefined)?.error;
    throw new ApiError(
      res.status,
      err?.code ?? "http_error",
      err?.message ?? `Request failed (${res.status}).`,
      err?.details ?? [],
    );
  }
  return data as T;
}

/** Call the API through the BFF: api("/cart"), api("/orders", {method: "POST", ...}). */
export function api<T>(path: string, options: Options = {}): Promise<T> {
  return request<T>(`/api/v1${path}`, options);
}

/** BFF-only auth routes (/api/auth/*). */
export function authApi<T>(path: string, options: Options = {}): Promise<T> {
  return request<T>(`/api/auth${path}`, options);
}

export function newIdempotencyKey(): string {
  return crypto.randomUUID();
}
