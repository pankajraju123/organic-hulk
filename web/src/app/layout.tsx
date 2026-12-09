import type { Metadata } from "next";
import { Noto_Sans } from "next/font/google";
import { Header } from "@/components/Header";
import { BRAND_NAME } from "@/lib/brand";
import { StoreProvider } from "@/lib/client/store";
import "./globals.css";

const notoSans = Noto_Sans({
  variable: "--font-noto-sans",
  subsets: ["latin", "devanagari"],
  weight: ["400", "500", "600", "700"],
});

export const metadata: Metadata = {
  title: { default: BRAND_NAME, template: `%s · ${BRAND_NAME}` },
  description: "Organic groceries and handmade goods, delivered across India.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en-IN" className={`${notoSans.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col font-sans">
        <StoreProvider>
          <Header />
          <main className="mx-auto w-full max-w-[1200px] flex-1 px-4 py-6 md:px-8">{children}</main>
        </StoreProvider>
      </body>
    </html>
  );
}
