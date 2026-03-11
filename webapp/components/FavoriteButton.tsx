"use client";

import { useState, useEffect } from "react";
import { fetcherAuth } from "@/lib/api";
import { useAppStore } from "@/lib/store";

interface FavoriteButtonProps {
  recipeId: number;
  size?: "sm" | "md" | "lg";
}

export default function FavoriteButton({
  recipeId,
  size = "md",
}: FavoriteButtonProps) {
  const { initData } = useAppStore();
  const [isFavorite, setIsFavorite] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const sizeClasses = {
    sm: "w-6 h-6",
    md: "w-8 h-8",
    lg: "w-10 h-10",
  };

  useEffect(() => {
    if (!initData) return;

    const loadStatus = async () => {
      try {
        const data = await fetcherAuth<{ is_favorite: boolean }>(
          `/favorites/${recipeId}/status`
        );
        setIsFavorite(data.is_favorite);
      } catch (err) {
        console.error("[FavoriteButton] Failed to load status:", err);
      }
    };
    loadStatus();
  }, [recipeId, initData]);

  const toggleFavorite = async (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();

    if (!initData) {
      setError("Откройте через Telegram для использования избранного");
      setTimeout(() => setError(null), 3000);
      return;
    }

    setLoading(true);
    setError(null);

    const optimisticValue = !isFavorite;
    setIsFavorite(optimisticValue);

    try {
      if (optimisticValue) {
        await fetcherAuth(`/favorites/${recipeId}`, { method: "POST" });
      } else {
        await fetcherAuth(`/favorites/${recipeId}`, { method: "DELETE" });
      }
    } catch (err: any) {
      console.error("[FavoriteButton] Failed to toggle:", err);
      setIsFavorite(!optimisticValue);
      setError("Не удалось обновить избранное");
      setTimeout(() => setError(null), 3000);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="relative">
      <button
        onClick={toggleFavorite}
        disabled={loading || !initData}
        className={`${sizeClasses[size]} flex items-center justify-center rounded-full transition-all ${
          isFavorite
            ? "text-red-500 hover:text-red-600"
            : "text-gray-400 hover:text-red-500"
        } ${loading ? "opacity-50 cursor-not-allowed" : ""} ${
          !initData ? "opacity-30 cursor-not-allowed" : ""
        }`}
        title={isFavorite ? "Удалить из избранного" : "Добавить в избранное"}
      >
        <svg
          className={`${sizeClasses[size]}`}
          fill={isFavorite ? "currentColor" : "none"}
          stroke="currentColor"
          strokeWidth={isFavorite ? 0 : 2}
          viewBox="0 0 24 24"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"
          />
        </svg>
      </button>
      {error && (
        <div className="absolute top-full left-1/2 -translate-x-1/2 mt-2 px-3 py-1 bg-red-600 text-white text-xs rounded whitespace-nowrap z-10">
          {error}
        </div>
      )}
    </div>
  );
}
