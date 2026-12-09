"use client";
import { usePathname, useRouter } from "next/navigation";
import { Suspense, useEffect, type ReactNode } from "react";
import { useStore } from "@/lib/client/store";
import { Spinner } from "./ui";

/** Renders children for signed-in users; otherwise sends them to sign in and back. */
export function RequireAuth({ children }: { children: ReactNode }) {
  // usePathname is request data on dynamic routes, so it needs its own Suspense boundary.
  return (
    <Suspense fallback={<Spinner />}>
      <Gate>{children}</Gate>
    </Suspense>
  );
}

function Gate({ children }: { children: ReactNode }) {
  const { user, ready } = useStore();
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (ready && !user) router.replace(`/sign-in?next=${encodeURIComponent(pathname)}`);
  }, [ready, user, router, pathname]);

  if (!ready || !user) return <Spinner />;
  return <>{children}</>;
}
