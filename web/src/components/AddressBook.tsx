"use client";
import { useCallback, useEffect, useState } from "react";
import { api, ApiError } from "@/lib/client/api";
import type { AddressList, AddressOut } from "@/lib/types";
import { AddressForm, AddressText } from "./AddressForm";
import { Alert, Badge, Spinner } from "./ui";

export function AddressBook() {
  const [addresses, setAddresses] = useState<AddressOut[] | null>(null);
  const [adding, setAdding] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setAddresses((await api<AddressList>("/addresses")).data);
  }, []);

  useEffect(() => {
    api<AddressList>("/addresses").then(
      (r) => setAddresses(r.data),
      () => setError("Could not load your addresses."),
    );
  }, []);

  async function act(fn: () => Promise<unknown>) {
    setError(null);
    try {
      await fn();
      await load();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Something went wrong.");
    }
  }

  if (!addresses) return error ? <Alert tone="error">{error}</Alert> : <Spinner />;

  return (
    <>
      <div className="mb-4 flex items-center justify-between">
        <h1 className="h1">Addresses</h1>
        {!adding && (
          <button type="button" className="btn-primary" onClick={() => setAdding(true)}>
            Add address
          </button>
        )}
      </div>
      {error && (
        <div className="mb-4">
          <Alert tone="error">{error}</Alert>
        </div>
      )}
      {adding && (
        <div className="card mb-6 p-4">
          <h2 className="h2 mb-4">New address</h2>
          <AddressForm
            onSaved={() => {
              setAdding(false);
              void load();
            }}
            onCancel={() => setAdding(false)}
          />
        </div>
      )}
      {addresses.length === 0 && !adding ? (
        <Alert tone="info">No saved addresses yet.</Alert>
      ) : (
        <ul className="grid gap-3 md:grid-cols-2">
          {addresses.map((a) => (
            <li key={a.id} className="card flex flex-col gap-3 p-4">
              <div className="flex items-start justify-between gap-2">
                <AddressText a={a} />
                {a.is_default && <Badge tone="info">Default</Badge>}
              </div>
              <div className="mt-auto flex gap-2">
                {!a.is_default && (
                  <button
                    type="button"
                    className="btn-text text-sm"
                    onClick={() => act(() => api(`/addresses/${a.id}/default`, { method: "POST" }))}
                  >
                    Make default
                  </button>
                )}
                <button
                  type="button"
                  className="btn-text text-sm text-error"
                  onClick={() => {
                    if (confirm("Delete this address?")) {
                      void act(() => api(`/addresses/${a.id}`, { method: "DELETE" }));
                    }
                  }}
                >
                  Delete
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
