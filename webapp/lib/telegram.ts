/**
 * Utilities for interacting with the Telegram WebApp SDK.
 * Only use in client components!
 */

import type { TelegramWebApp } from "./types";

export function getTelegramWebApp(): TelegramWebApp | null {
  if (typeof window === "undefined") return null;
  return window.Telegram?.WebApp ?? null;
}

export function initTelegramWebApp(): void {
  const webApp = getTelegramWebApp();
  if (!webApp) {
    console.warn("Telegram WebApp SDK not found");
    return;
  }

  webApp.ready();
  webApp.expand();

  console.log("[Telegram WebApp] Ready and expanded", {
    version: webApp.version,
    platform: webApp.platform,
    colorScheme: webApp.colorScheme,
  });
}

export function getInitData(): string | null {
  const webApp = getTelegramWebApp();
  return webApp?.initData ?? null;
}

export function getTelegramUser() {
  const webApp = getTelegramWebApp();
  return webApp?.initDataUnsafe?.user ?? null;
}
