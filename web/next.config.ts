import type { NextConfig } from "next";

// https image hosts the optimizer may fetch from (comma-separated, e.g. "cdn.example.com").
// API-served /media images are loaded directly (unoptimized), so no local-IP access is needed.
const imageHosts = (process.env.NEXT_IMAGE_HOSTS ?? "")
  .split(",")
  .map((h) => h.trim())
  .filter(Boolean);

const nextConfig: NextConfig = {
  cacheComponents: true,
  partialPrefetching: true,
  images: {
    remotePatterns: imageHosts.map((hostname) => ({ protocol: "https" as const, hostname })),
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
