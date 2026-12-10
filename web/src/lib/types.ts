// Aliases over the generated OpenAPI types (src/lib/api/schema.d.ts; `npm run gen:api`).
import type { components } from "@/lib/api/schema";

type S = components["schemas"];

export type Money = S["Money"];
export type ProductListItem = S["ProductListItem"];
export type ProductList = S["ProductList"];
export type ProductDetail = S["ProductDetail"];
export type VariantDetail = S["VariantDetail"];
export type CartOut = S["CartOut"];
export type CartItemOut = S["CartItemOut"];
export type AddressOut = S["AddressOut"];
export type AddressCreate = S["AddressCreate"];
export type AddressList = S["AddressList"];
export type StateList = S["StateList"];
export type OrderOut = S["OrderOut"];
export type OrderList = S["OrderList"];
export type OrderSummaryOut = S["OrderSummaryOut"];
export type PaymentSessionOut = S["PaymentSessionOut"];
export type PlaceOrder = S["PlaceOrder"];
export type UserProfile = S["UserProfile"];
export type SignInResponse = S["SignInResponse"];
export type TokenPair = S["TokenPair"];
export type ErrorDetail = S["ErrorDetail"];
export type ErrorBody = S["ErrorBody"];
export type OrderStatus = OrderOut["status"];
export type CategoryOut = S["CategoryOut"];
export type CategoryList = S["CategoryList"];
export type ProductImageOut = S["ProductImageOut"];
export type RelatedProducts = S["RelatedProducts"];
export type Badge = ProductListItem["badges"][number];
export type Sort = "newest" | "featured" | "price_asc" | "price_desc";
