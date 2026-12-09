"use client";
import { useEffect, useState, type FormEvent } from "react";
import { api, ApiError } from "@/lib/client/api";
import type { AddressCreate, AddressOut, StateList } from "@/lib/types";
import { Alert } from "./ui";

type Fields = Omit<AddressCreate, "is_default" | "line2" | "landmark" | "state_code"> & {
  line2: string;
  landmark: string;
  state_code: AddressCreate["state_code"] | ""; // "" until a state is picked
};
const EMPTY: Fields = {
  full_name: "",
  phone: "",
  line1: "",
  line2: "",
  landmark: "",
  city: "",
  state_code: "",
  pincode: "",
};

let statesCache: StateList["data"] | null = null;

export function AddressForm({
  onSaved,
  onCancel,
  showDefault = true,
}: {
  onSaved: (address: AddressOut) => void;
  onCancel?: () => void;
  showDefault?: boolean;
}) {
  const [fields, setFields] = useState<Fields>(EMPTY);
  const [makeDefault, setMakeDefault] = useState(false);
  const [states, setStates] = useState(statesCache ?? []);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (statesCache) return;
    api<StateList>("/addresses/states").then((r) => {
      statesCache = r.data;
      setStates(r.data);
    }, () => setError("Could not load the list of states."));
  }, []);

  const set = (name: keyof Fields) => (e: { target: { value: string } }) =>
    setFields((f) => ({ ...f, [name]: e.target.value }));

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setErrors({});
    setError(null);
    try {
      const body: AddressCreate = {
        ...fields,
        state_code: fields.state_code as AddressCreate["state_code"], // `required` select
        line2: fields.line2.trim() || null,
        landmark: fields.landmark.trim() || null,
        is_default: makeDefault,
      };
      onSaved(await api<AddressOut>("/addresses", { method: "POST", body }));
      setFields(EMPTY);
    } catch (err) {
      if (err instanceof ApiError) {
        setErrors(err.fieldErrors());
        setError(err.code === "validation_error" ? "Please check the highlighted fields." : err.message);
      } else setError("Could not save the address.");
    } finally {
      setBusy(false);
    }
  }

  const field = (name: keyof Fields, label: string, props: Record<string, unknown> = {}) => (
    <div>
      <label className="label" htmlFor={`addr-${name}`}>
        {label}
      </label>
      <input
        id={`addr-${name}`}
        className="input"
        value={fields[name]}
        onChange={set(name)}
        aria-invalid={Boolean(errors[name])}
        aria-describedby={errors[name] ? `addr-${name}-error` : undefined}
        {...props}
      />
      {errors[name] && (
        <p id={`addr-${name}-error`} className="mt-1 text-xs text-error">
          {errors[name]}
        </p>
      )}
    </div>
  );

  return (
    <form className="grid gap-4 sm:grid-cols-2" onSubmit={submit}>
      {field("full_name", "Full name", { required: true, autoComplete: "name", maxLength: 100 })}
      {field("phone", "Mobile number (for the courier)", {
        required: true,
        autoComplete: "tel",
        inputMode: "tel",
        placeholder: "98765 43210",
      })}
      <div className="sm:col-span-2">
        {field("line1", "House / flat / building", { required: true, autoComplete: "address-line1" })}
      </div>
      <div className="sm:col-span-2">
        {field("line2", "Street / area (optional)", { autoComplete: "address-line2" })}
      </div>
      {field("landmark", "Landmark (optional)")}
      {field("city", "City / town", { required: true, autoComplete: "address-level2" })}
      <div>
        <label className="label" htmlFor="addr-state_code">
          State / UT
        </label>
        <select
          id="addr-state_code"
          className="input"
          required
          value={fields.state_code}
          onChange={set("state_code")}
          aria-invalid={Boolean(errors.state_code)}
        >
          <option value="">Select…</option>
          {states.map((s) => (
            <option key={s.code} value={s.code}>
              {s.name}
            </option>
          ))}
        </select>
        {errors.state_code && <p className="mt-1 text-xs text-error">{errors.state_code}</p>}
      </div>
      {field("pincode", "PIN code", {
        required: true,
        inputMode: "numeric",
        autoComplete: "postal-code",
        maxLength: 6,
        pattern: "[1-9][0-9]{5}",
      })}
      {showDefault && (
        <label className="flex min-h-12 items-center gap-2 text-sm sm:col-span-2">
          <input type="checkbox" className="size-5" checked={makeDefault} onChange={(e) => setMakeDefault(e.target.checked)} />
          Make this my default address
        </label>
      )}
      {error && (
        <div className="sm:col-span-2">
          <Alert tone="error">{error}</Alert>
        </div>
      )}
      <div className="flex gap-3 sm:col-span-2">
        <button className="btn-primary" disabled={busy}>
          {busy ? "Saving…" : "Save address"}
        </button>
        {onCancel && (
          <button type="button" className="btn-secondary" onClick={onCancel}>
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}

export function AddressText({ a }: { a: Pick<AddressOut, "full_name" | "phone" | "line1" | "line2" | "landmark" | "city" | "state_name" | "pincode"> }) {
  return (
    <address className="text-sm leading-5 not-italic">
      <strong>{a.full_name}</strong>
      <br />
      {a.line1}
      {a.line2 && <>, {a.line2}</>}
      {a.landmark && <>, near {a.landmark}</>}
      <br />
      {a.city}, {a.state_name} {a.pincode}
      <br />
      <span className="text-fg-secondary">{a.phone}</span>
    </address>
  );
}
