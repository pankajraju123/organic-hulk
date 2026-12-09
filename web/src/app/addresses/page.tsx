import type { Metadata } from "next";
import { AddressBook } from "@/components/AddressBook";
import { RequireAuth } from "@/components/RequireAuth";

export const metadata: Metadata = { title: "Addresses" };

export default function AddressesPage() {
  return (
    <RequireAuth>
      <AddressBook />
    </RequireAuth>
  );
}
