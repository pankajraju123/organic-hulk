import type { Metadata } from "next";
import { Suspense } from "react";
import { SignInForm } from "@/components/SignInForm";
import { Spinner } from "@/components/ui";

export const metadata: Metadata = { title: "Sign in" };

export default function SignInPage() {
  return (
    <div className="container-page py-8 md:py-12">
      <Suspense fallback={<Spinner />}>
        <SignInForm />
      </Suspense>
    </div>
  );
}
