import type { NextRequest } from "next/server";
import { API_V1 } from "@/lib/server/config";
import { errorJson, isSameOrigin } from "@/lib/server/session";

// Email OTP step 1: forwarded as is (no tokens involved).
export async function POST(req: NextRequest) {
  if (!isSameOrigin(req)) return errorJson(403, "forbidden", "Cross-site request refused.");
  const res = await fetch(`${API_V1}/auth/otp/email/request`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: await req.text(),
    cache: "no-store",
  });
  const headers = new Headers({ "Content-Type": "application/json" });
  const retry = res.headers.get("retry-after");
  if (retry) headers.set("Retry-After", retry);
  return new Response(await res.text(), { status: res.status, headers });
}
