import { NextResponse, type NextRequest } from "next/server";
import { API_V1 } from "@/lib/server/config";
import { errorJson, isSameOrigin, setSession } from "@/lib/server/session";
import type { SignInResponse } from "@/lib/types";

// Email OTP step 2: tokens go into httpOnly cookies; the browser only gets the user.
export async function POST(req: NextRequest) {
  if (!isSameOrigin(req)) return errorJson(403, "forbidden", "Cross-site request refused.");
  const res = await fetch(`${API_V1}/auth/otp/email/verify`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: await req.text(),
    cache: "no-store",
  });
  if (!res.ok) {
    return new Response(await res.text(), {
      status: res.status,
      headers: { "Content-Type": "application/json" },
    });
  }
  const data = (await res.json()) as SignInResponse;
  const out = NextResponse.json({ user: data.user, is_new_user: data.is_new_user });
  setSession(out, data);
  return out;
}
