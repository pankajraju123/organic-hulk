"use client";
// Signed-in user, cart, categories and the cart drawer, shared by header, pages and drawer.
import { useRouter } from "next/navigation";
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import type { CartOut, CategoryList, CategoryOut, UserProfile } from "@/lib/types";
import { api, ApiError, authApi } from "./api";

type Store = {
  user: UserProfile | null;
  ready: boolean; // the session check has finished
  cart: CartOut | null;
  setCart: (cart: CartOut | null) => void;
  categories: CategoryOut[];
  cartOpen: boolean;
  setCartOpen: (open: boolean) => void;
  /** Set a variant's cart quantity (0 removes). Signed-out users are sent to sign in. */
  setQuantity: (variantId: string, quantity: number) => Promise<void>;
  busyVariant: string | null;
  cartError: string | null;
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
  const router = useRouter();
  const [user, setUser] = useState<UserProfile | null>(null);
  const [cart, setCart] = useState<CartOut | null>(null);
  const [ready, setReady] = useState(false);
  const [categories, setCategories] = useState<CategoryOut[]>([]);
  const [cartOpen, setCartOpen] = useState(false);
  const [busyVariant, setBusyVariant] = useState<string | null>(null);
  const [cartError, setCartError] = useState<string | null>(null);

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
    setCartOpen(false);
  }, []);

  const setQuantity = useCallback(
    async (variantId: string, quantity: number) => {
      if (!user) {
        router.push(`/sign-in?next=${encodeURIComponent(window.location.pathname)}`);
        return;
      }
      setBusyVariant(variantId);
      setCartError(null);
      try {
        setCart(
          quantity <= 0
            ? await api<CartOut>(`/cart/items/${variantId}`, { method: "DELETE" })
            : await api<CartOut>(`/cart/items/${variantId}`, { method: "PUT", body: { quantity } }),
        );
      } catch (e) {
        setCartError(e instanceof ApiError ? e.message : "Could not update the cart.");
        setCart(await api<CartOut>("/cart").catch(() => null));
      } finally {
        setBusyVariant(null);
      }
    },
    [user, router],
  );

  useEffect(() => {
    let active = true;
    fetchSession().then((session) => active && apply(session));
    api<CategoryList>("/categories").then(
      (r) => active && setCategories(r.data),
      () => undefined, // navigation still works without categories
    );
    return () => {
      active = false;
    };
  }, [apply]);

  const value = useMemo(
    () => ({
      user,
      ready,
      cart,
      setCart,
      categories,
      cartOpen,
      setCartOpen,
      setQuantity,
      busyVariant,
      cartError,
      reload,
      signOut,
    }),
    [user, ready, cart, categories, cartOpen, setQuantity, busyVariant, cartError, reload, signOut],
  );
  return <StoreContext.Provider value={value}>{children}</StoreContext.Provider>;
}

export function useStore(): Store {
  const store = useContext(StoreContext);
  if (!store) throw new Error("useStore outside StoreProvider");
  return store;
}

/** Quantity of a variant currently in the cart (0 if none). */
export function useCartQuantity(variantId: string | undefined): number {
  const { cart } = useStore();
  return (variantId && cart?.items.find((i) => i.variant_id === variantId)?.quantity) || 0;
}
