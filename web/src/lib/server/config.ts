// Server-only settings. The browser never talks to the API directly (SOT §4 "Session storage").
export const API_BASE_URL = (process.env.API_BASE_URL ?? "http://127.0.0.1:8000").replace(/\/$/, "");
export const API_V1 = `${API_BASE_URL}/api/v1`;
