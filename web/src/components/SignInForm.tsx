"use client";
import { useRouter, useSearchParams } from "next/navigation";
import { useState, type FormEvent } from "react";
import { ApiError, authApi } from "@/lib/client/api";
import { useStore } from "@/lib/client/store";
import { Alert } from "./ui";

type Step = "email" | "code";

function safeNext(next: string | null): string {
  return next && next.startsWith("/") && !next.startsWith("//") ? next : "/";
}

export function SignInForm() {
  const router = useRouter();
  const next = safeNext(useSearchParams().get("next"));
  const { reload } = useStore();
  const [step, setStep] = useState<Step>("email");
  const [email, setEmail] = useState("");
  const [code, setCode] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  async function requestCode(e?: FormEvent) {
    e?.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await authApi("/otp/request", { method: "POST", body: { email } });
      setStep("code");
      setNotice(
        `We sent a 6-digit code to ${email.trim().toLowerCase()}. In local development it is printed in the API server's terminal.`,
      );
    } catch (err) {
      if (err instanceof ApiError && err.code === "otp_rate_limited") {
        const wait = (err.details[0]?.meta as { retry_after_seconds?: number } | undefined)
          ?.retry_after_seconds;
        setError(wait ? `Please wait ${wait} s before asking for another code.` : err.message);
      } else {
        setError(err instanceof ApiError ? err.message : "Could not send the code.");
      }
    } finally {
      setBusy(false);
    }
  }

  async function verify(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await authApi("/otp/verify", { method: "POST", body: { email, code } });
      await reload();
      router.replace(next);
    } catch (err) {
      if (err instanceof ApiError && err.code === "otp_invalid") {
        const left = (err.details[0]?.meta as { attempts_remaining?: number } | undefined)
          ?.attempts_remaining;
        setError(left !== undefined ? `Wrong code. ${left} attempt(s) left.` : err.message);
      } else {
        setError(err instanceof ApiError ? err.message : "Could not sign in.");
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="card mx-auto mt-6 max-w-md p-6">
      <h1 className="h1">Sign in</h1>
      <p className="mt-1 text-sm text-fg-secondary">
        No password needed: we email you a one-time code. New here? This creates your account.
      </p>

      {step === "email" ? (
        <form className="mt-6 space-y-4" onSubmit={requestCode}>
          <div>
            <label className="label" htmlFor="email">
              Email
            </label>
            <input
              id="email"
              className="input"
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>
          {error && <Alert tone="error">{error}</Alert>}
          <button className="btn-primary w-full" disabled={busy || !email}>
            {busy ? "Sending…" : "Send code"}
          </button>
        </form>
      ) : (
        <form className="mt-6 space-y-4" onSubmit={verify}>
          {notice && <Alert tone="info">{notice}</Alert>}
          <div>
            <label className="label" htmlFor="code">
              6-digit code
            </label>
            <input
              id="code"
              className="input tabular tracking-[0.3em]"
              inputMode="numeric"
              autoComplete="one-time-code"
              pattern="[0-9]{6}"
              maxLength={6}
              required
              value={code}
              onChange={(e) => setCode(e.target.value.replace(/\D/g, ""))}
            />
          </div>
          {error && <Alert tone="error">{error}</Alert>}
          <button className="btn-primary w-full" disabled={busy || code.length !== 6}>
            {busy ? "Checking…" : "Sign in"}
          </button>
          <div className="flex justify-between">
            <button type="button" className="btn-text text-sm" onClick={() => setStep("email")}>
              Change email
            </button>
            <button type="button" className="btn-text text-sm" disabled={busy} onClick={() => requestCode()}>
              Resend code
            </button>
          </div>
        </form>
      )}
    </div>
  );
}
