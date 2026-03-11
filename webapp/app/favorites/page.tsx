"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import TopBar from "@/components/TopBar";
import RecipeCard from "@/components/RecipeCard";
import Skeleton from "@/components/Skeleton";
import ErrorMessage from "@/components/ErrorMessage";
import { useAppStore } from "@/lib/store";
import { fetcherAuth } from "@/lib/api";
import type { RecipeListItem } from "@/lib/types";

const ITEMS_PER_PAGE = 20;

export default function FavoritesPage() {
  const router = useRouter();
  const { lang, initData } = useAppStore();
  const [recipes, setRecipes] = useState<RecipeListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasMore, setHasMore] = useState(true);
  const [offset, setOffset] = useState(0);

  useEffect(() => {
    if (!initData) {
      setError("Откройте через Telegram для доступа к избранному");
      setLoading(false);
      return;
    }

    const loadFavorites = async () => {
      setLoading(true);
      setError(null);
      setOffset(0);
      setRecipes([]);

      try {
        const data = await fetcherAuth<RecipeListItem[]>(
          `/favorites?limit=${ITEMS_PER_PAGE}&offset=0`,
          { lang }
        );
        setRecipes(data);
        setHasMore(data.length === ITEMS_PER_PAGE);
      } catch (err: any) {
        console.error("[Favorites] Failed to load:", err);
        setError("Не удалось загрузить избранное");
      } finally {
        setLoading(false);
      }
    };
    loadFavorites();
  }, [lang, initData]);

  const loadMore = async () => {
    if (loadingMore || !hasMore || !initData) return;

    setLoadingMore(true);
    const newOffset = offset + ITEMS_PER_PAGE;

    try {
      const data = await fetcherAuth<RecipeListItem[]>(
        `/favorites?limit=${ITEMS_PER_PAGE}&offset=${newOffset}`,
        { lang }
      );
      setRecipes((prev) => [...prev, ...data]);
      setOffset(newOffset);
      setHasMore(data.length === ITEMS_PER_PAGE);
    } catch (err) {
      console.error("[Favorites] Failed to load more:", err);
    } finally {
      setLoadingMore(false);
    }
  };

  return (
    <>
      <TopBar title="Избранное" />
      <main className="max-w-screen-lg mx-auto px-4 py-6">
        <button
          onClick={() => router.back()}
          className="flex items-center gap-2 text-blue-600 dark:text-blue-400 hover:underline mb-4"
        >
          <svg
            className="w-5 h-5"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M15 19l-7-7 7-7"
            />
          </svg>
          Назад
        </button>

        {error && (
          <div className="mb-4">
            <ErrorMessage message={error} />
          </div>
        )}

        {loading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {[1, 2, 3, 4].map((i) => (
              <Skeleton key={i} />
            ))}
          </div>
        ) : recipes.length > 0 ? (
          <>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6">
              {recipes.map((recipe) => (
                <RecipeCard key={recipe.id} recipe={recipe} />
              ))}
            </div>
            {hasMore && (
              <div className="flex justify-center">
                <button
                  onClick={loadMore}
                  disabled={loadingMore}
                  className="px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-medium rounded-lg transition-colors"
                >
                  {loadingMore ? "Загрузка..." : "Загрузить ещё"}
                </button>
              </div>
            )}
          </>
        ) : (
          <div className="text-center py-12">
            <svg
              className="w-20 h-20 mx-auto text-gray-300 dark:text-gray-700 mb-4"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={1.5}
                d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"
              />
            </svg>
            <p className="text-gray-600 dark:text-gray-400 text-lg">
              Пока нет избранных рецептов
            </p>
            <p className="text-gray-500 dark:text-gray-500 text-sm mt-2">
              Нажмите ❤️ на любом рецепте, чтобы добавить его сюда
            </p>
          </div>
        )}
      </main>
    </>
  );
}
