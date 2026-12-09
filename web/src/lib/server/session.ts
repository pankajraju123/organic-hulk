// BFF session: tokens live only in httpOnly cookies set by Next.js route handlers.
import type { NextRequest, NextResponse } from "next/server";
import type { TokenPair } from "@/lib/types";
import { API_V1 } from "./config";

export const ACCESS_COOKIE = "ps_at";
export const REFRESH_COOKIE = "ps_rt";

// Secure by default in production builds; http://localhost dev needs it off.
const SECURE = process.env.COOKIE_SECURE
  ? process.env.COOKIE_SECURE === "true"
  : process.env.NODE_ENV === "production";

export function readSession(req: NextRequest): { access?: string; refresh?: string } {
  return {
    access: req.cookies.get(ACCESS_COOKIE)?.value,
    refresh: req.cookies.get(REFRESH_COOKIE)?.value,
  };
}

export function setSession(res: NextResponse, tokens: TokenPair): void {
  res.cookies.set(ACCESS_COOKIE, tokens.access_token, {
    httpOnly: true,
    secure: SECURE,
    sameSite: "lax",
    path: "/",
    // Expire a little early so we refresh before the API rejects it.
    maxAge: Math.max(tokens.expires_in - 30, 30),
  });
  res.cookies.set(REFRESH_COOKIE, tokens.refresh_token, {
    httpOnly: true,
    secure: SECURE,
    sameSite: "strict",
    path: "/api", // only BFF route handlers ever see it
    maxAge: tokens.refresh_expires_in,
  });
}

export function clearSession(res: NextResponse): void {
  res.cookies.set(ACCESS_COOKIE, "", { path: "/", maxAge: 0 });
  res.cookies.set(REFRESH_COOKIE, "", { path: "/api", maxAge: 0 });
}

// Single-flight refresh. Refresh tokens rotate and a reused one revokes the whole sign-in
// (SOT §4), so parallel requests holding the same old token must share one refresh call.
// Results are kept briefly so requests that arrive just after still get the new pair.
type Pending = { promise: Promise<TokenPair | null>; at: number };
const g = globalThis as typeof globalThis & { __psRefresh?: Map<string, Pending> };
const inflight = (g.__psRefresh ??= new Map());
const KEEP_MS = 30_000;

export function refreshTokens(refreshToken: string): Promise<TokenPair | null> {
  const now = Date.now();
  for (const [key, entry] of inflight) if (now - entry.at > KEEP_MS) inflight.delete(key);
  const existing = inflight.get(refreshToken);
  if (existing) return existing.promise;
  const promise = fetch(`${API_V1}/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: refreshToken }),
    cache: "no-store",
  })
    .then(async (res) => (res.ok ? ((await res.json()) as TokenPair) : null))
    .catch(() => null);
  inflight.set(refreshToken, { promise, at: now });
  return promise;
}

/** CSRF guard for state-changing BFF routes: the Origin must be this site (SOT §4). */
export function isSameOrigin(req: NextRequest): boolean {
  const origin = req.headers.get("origin");
  const host = req.headers.get("x-forwarded-host") ?? req.headers.get("host");
  if (!origin || !host) return false;
  try {
    return new URL(origin).host === host;
  } catch {
    return false;
  }
}

export function errorJson(status: number, code: string, message: string): Response {
  return Response.json({ error: { code, message, details: [], request_id: "" } }, { status });
}
