/**
 * Zustand store for global application state.
 */

import { create } from "zustand";
import type { AuthState, Lang } from "./types";

interface AppState {
  lang: Lang;
  auth: AuthState;
  initData: string | null;
  setLang: (lang: Lang) => void;
  setAuth: (auth: AuthState) => void;
  setInitData: (initData: string | null) => void;
}

export const useAppStore = create<AppState>((set) => ({
  lang: (process.env.NEXT_PUBLIC_DEFAULT_LANG as Lang) || "ru",
  auth: { ok: false, telegram_id: null, user_id: null },
  initData: null,
  setLang: (lang) => set({ lang }),
  setAuth: (auth) => set({ auth }),
  setInitData: (initData) => set({ initData }),
}));
