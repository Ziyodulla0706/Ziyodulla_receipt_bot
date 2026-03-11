/**
 * Universal API client for backend requests.
 */

import type { Lang } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export interface FetcherOptions {
  method?: "GET" | "POST" | "PUT" | "DELETE";
  body?: any;
  lang?: Lang;
  requiresAuth?: boolean;
}

export async function fetcher<T>(
  endpoint: string,
  options: FetcherOptions = {}
): Promise<T> {
  const { method = "GET", body, lang = "ru", requiresAuth = false } = options;

  const url = new URL(endpoint, API_BASE);
  url.searchParams.set("lang", lang);

  const headers: HeadersInit = {
    "Content-Type": "application/json",
  };

  if (requiresAuth) {
    if (typeof window === "undefined") {
      throw new Error("Authenticated requests can only be made from client side");
    }
    const initData = window.localStorage.getItem("tg_init_data");
    if (!initData) {
      throw new Error("Authentication required: no initData found");
    }
    headers["X-TG-INIT-DATA"] = initData;
  }

  const config: RequestInit = {
    method,
    headers,
  };

  if (body && method !== "GET") {
    config.body = JSON.stringify(body);
  }

  const response = await fetch(url.toString(), config);

  if (!response.ok) {
    throw new Error(`API error: ${response.status} ${response.statusText}`);
  }

  return response.json();
}

/**
 * Convenience wrapper for authenticated requests.
 */
export async function fetcherAuth<T>(
  endpoint: string,
  options: Omit<FetcherOptions, "requiresAuth"> = {}
): Promise<T> {
  return fetcher<T>(endpoint, { ...options, requiresAuth: true });
}
