import { NextResponse, type NextRequest } from "next/server";
import { API_V1 } from "@/lib/server/config";
import { clearSession, errorJson, isSameOrigin, readSession } from "@/lib/server/session";

// Revokes this sign-in at the API (other devices stay signed in) and clears the cookies.
export async function POST(req: NextRequest) {
  if (!isSameOrigin(req)) return errorJson(403, "forbidden", "Cross-site request refused.");
  const { refresh } = readSession(req);
  if (refresh) {
    await fetch(`${API_V1}/auth/logout`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refresh }),
      cache: "no-store",
    }).catch(() => undefined); // signing out locally must always work
  }
  const out = new NextResponse(null, { status: 204 });
  clearSession(out);
  return out;
}
