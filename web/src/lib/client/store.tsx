"use client";
// Signed-in user + cart, shared by the header and pages.
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import type { CartOut, UserProfile } from "@/lib/types";
import { api, ApiError, authApi } from "./api";

type Store = {
  user: UserProfile | null;
  ready: boolean; // the session check has finished
  cart: CartOut | null;
  setCart: (cart: CartOut | null) => void;
  reload: () => Promise<void>;
  signOut: () => Promise<void>;
};

const StoreContext = createContext<Store | null>(null);

type Session = { user: UserProfile | null; cart: CartOut | null };

async function fetchSession(): Promise<Session> {
  try {
    const user = await api<UserProfile>("/me");
    return { user, cart: await api<CartOut>("/cart") };
  } catch (e) {
    if (!(e instanceof ApiError && e.status === 401)) console.error(e);
    return { user: null, cart: null };
  }
}

export function StoreProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [cart, setCart] = useState<CartOut | null>(null);
  const [ready, setReady] = useState(false);

  const apply = useCallback((session: Session) => {
    setUser(session.user);
    setCart(session.cart);
    setReady(true);
  }, []);

  const reload = useCallback(async () => apply(await fetchSession()), [apply]);

  const signOut = useCallback(async () => {
    await authApi("/logout", { method: "POST" });
    setUser(null);
    setCart(null);
  }, []);

  useEffect(() => {
    let active = true;
    fetchSession().then((session) => active && apply(session));
    return () => {
      active = false;
    };
  }, [apply]);

  const value = useMemo(
    () => ({ user, ready, cart, setCart, reload, signOut }),
    [user, ready, cart, reload, signOut],
  );
  return <StoreContext.Provider value={value}>{children}</StoreContext.Provider>;
}

export function useStore(): Store {
  const store = useContext(StoreContext);
  if (!store) throw new Error("useStore outside StoreProvider");
  return store;
}
