"use client";

import Link from "next/link";
import LanguageSwitch from "./LanguageSwitch";

interface TopBarProps {
  title?: string;
}

export default function TopBar({ title = "Рецепты" }: TopBarProps) {
  return (
    <header className="sticky top-0 z-50 bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800">
      <div className="max-w-screen-lg mx-auto px-4 py-3 flex items-center justify-between gap-4">
        <h1 className="text-xl font-bold text-gray-900 dark:text-white flex-1 truncate">
          {title}
        </h1>
        <div className="flex items-center gap-3">
          <Link
            href="/favorites"
            className="p-2 text-gray-600 dark:text-gray-400 hover:text-red-500 dark:hover:text-red-400 transition-colors"
            title="Избранное"
          >
            <svg
              className="w-6 h-6"
              fill="none"
              stroke="currentColor"
              strokeWidth={2}
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"
              />
            </svg>
          </Link>
          <LanguageSwitch />
        </div>
      </div>
    </header>
  );
}
