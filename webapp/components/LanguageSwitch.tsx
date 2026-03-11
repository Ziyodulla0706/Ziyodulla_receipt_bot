"use client";

import { useAppStore } from "@/lib/store";
import type { Lang } from "@/lib/types";

const LANGUAGES: { code: Lang; label: string }[] = [
  { code: "ru", label: "RU" },
  { code: "uz", label: "UZ" },
];

export default function LanguageSwitch() {
  const { lang, setLang } = useAppStore();

  return (
    <div className="flex gap-1 bg-gray-200 dark:bg-gray-700 rounded-lg p-1">
      {LANGUAGES.map((l) => (
        <button
          key={l.code}
          onClick={() => setLang(l.code)}
          className={`px-3 py-1 rounded-md text-sm font-medium transition-colors ${
            lang === l.code
              ? "bg-white dark:bg-gray-800 text-gray-900 dark:text-white shadow-sm"
              : "text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white"
          }`}
        >
          {l.label}
        </button>
      ))}
    </div>
  );
}
