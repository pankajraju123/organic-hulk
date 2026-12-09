// BFF proxy: /api/v1/* → FastAPI /api/v1/*, attaching the Bearer token from the httpOnly
// cookie and refreshing it once when it has expired. Token-bearing routes (auth/*) and
// gateway webhooks are not reachable through here.
import { NextResponse, type NextRequest } from "next/server";
import { API_V1 } from "@/lib/server/config";
import {
  clearSession,
  errorJson,
  isSameOrigin,
  readSession,
  refreshTokens,
  setSession,
} from "@/lib/server/session";
import type { TokenPair } from "@/lib/types";

const BLOCKED = new Set(["auth", "webhooks"]);
const FORWARD_REQUEST = ["content-type", "idempotency-key", "accept"];
const FORWARD_RESPONSE = ["content-type", "idempotent-replayed", "x-request-id", "retry-after"];

async function handle(req: NextRequest, ctx: RouteContext<"/api/v1/[...path]">) {
  const { path } = await ctx.params;
  if (BLOCKED.has(path[0])) return errorJson(404, "not_found", "Not found.");
  const unsafe = !["GET", "HEAD"].includes(req.method);
  if (unsafe && !isSameOrigin(req)) {
    return errorJson(403, "forbidden", "Cross-site request refused.");
  }

  const url = `${API_V1}/${path.map(encodeURIComponent).join("/")}${req.nextUrl.search}`;
  const body = unsafe ? await req.arrayBuffer() : undefined;
  const call = (access?: string) => {
    const headers = new Headers();
    for (const name of FORWARD_REQUEST) {
      const value = req.headers.get(name);
      if (value) headers.set(name, value);
    }
    if (access) headers.set("Authorization", `Bearer ${access}`);
    return fetch(url, { method: req.method, headers, body, cache: "no-store" });
  };

  const session = readSession(req);
  let tokens: TokenPair | null = null;
  let refreshFailed = false;
  let access = session.access;
  if (!access && session.refresh) {
    tokens = await refreshTokens(session.refresh);
    refreshFailed = tokens === null;
    access = tokens?.access_token;
  }
  let res = await call(access);
  if (res.status === 401 && session.refresh && !tokens && !refreshFailed) {
    tokens = await refreshTokens(session.refresh);
    refreshFailed = tokens === null;
    if (tokens) res = await call(tokens.access_token);
  }

  const headers = new Headers();
  for (const name of FORWARD_RESPONSE) {
    const value = res.headers.get(name);
    if (value) headers.set(name, value);
  }
  const payload = res.status === 204 ? null : await res.arrayBuffer();
  const out = new NextResponse(payload, { status: res.status, headers });
  if (tokens) setSession(out, tokens);
  else if (refreshFailed || (res.status === 401 && session.access)) clearSession(out);
  return out;
}

export {
  handle as GET,
  handle as POST,
  handle as PUT,
  handle as PATCH,
  handle as DELETE,
};
