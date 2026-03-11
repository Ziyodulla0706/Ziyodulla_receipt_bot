/**
 * Authentication utilities — verify initData with backend.
 */

import type { AuthState } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export async function verifyTelegramWebApp(initData: string): Promise<AuthState> {
  if (!initData) {
    return { ok: false, telegram_id: null, user_id: null };
  }

  try {
    const response = await fetch(`${API_BASE}/auth/telegram-webapp/verify`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ init_data: initData }),
    });

    if (!response.ok) {
      console.error(
        "[Auth] Verify failed:",
        response.status,
        await response.text()
      );
      return { ok: false, telegram_id: null, user_id: null };
    }

    const data = await response.json();
    return {
      ok: data.ok ?? false,
      telegram_id: data.telegram_id ?? null,
      user_id: data.user_id ?? null,
    };
  } catch (err) {
    console.error("[Auth] Verify error:", err);
    return { ok: false, telegram_id: null, user_id: null };
  }
}
