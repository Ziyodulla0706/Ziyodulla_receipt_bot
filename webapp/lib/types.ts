/**
 * Type definitions for the Recipes WebApp.
 */

export type Lang = "ru" | "uz";

export interface TelegramUser {
  id: number;
  first_name: string;
  last_name?: string;
  username?: string;
  language_code?: string;
}

export interface AuthState {
  ok: boolean;
  telegram_id: number | null;
  user_id: number | null;
}

export interface CategoryOut {
  id: number;
  title: string;
}

export interface RecipeListItem {
  id: number;
  title: string;
  image_url: string | null;
  total_time: number;
  difficulty: number;
  servings_default: number;
}

export interface RecipeIngredient {
  ingredient_id: number;
  name: string;
  qty: number | null;
  unit: string | null;
  note: string | null;
}

export interface RecipeDetail {
  id: number;
  category_id: number | null;
  prep_time_min: number;
  cook_time_min: number;
  total_time: number;
  difficulty: number;
  servings_default: number;
  image_url: string | null;
  created_at: string;
  title: string;
  description: string | null;
  steps: string[];
  ingredients: RecipeIngredient[];
}

export interface TelegramWebApp {
  initData: string;
  initDataUnsafe: {
    user?: TelegramUser;
    auth_date?: number;
    hash?: string;
    [key: string]: any;
  };
  version: string;
  platform: string;
  colorScheme: "light" | "dark";
  themeParams: Record<string, string>;
  isExpanded: boolean;
  viewportHeight: number;
  viewportStableHeight: number;
  headerColor: string;
  backgroundColor: string;
  ready: () => void;
  expand: () => void;
  close: () => void;
  MainButton: {
    text: string;
    color: string;
    textColor: string;
    isVisible: boolean;
    isActive: boolean;
    isProgressVisible: boolean;
    setText: (text: string) => void;
    onClick: (callback: () => void) => void;
    offClick: (callback: () => void) => void;
    show: () => void;
    hide: () => void;
    enable: () => void;
    disable: () => void;
    showProgress: (leaveActive?: boolean) => void;
    hideProgress: () => void;
  };
}

declare global {
  interface Window {
    Telegram?: {
      WebApp: TelegramWebApp;
    };
  }
}
