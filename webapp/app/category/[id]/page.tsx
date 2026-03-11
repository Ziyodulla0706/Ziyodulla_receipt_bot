"use client";

import { useEffect, useState } from "react";
import TopBar from "@/components/TopBar";
import RecipeCard from "@/components/RecipeCard";
import Skeleton from "@/components/Skeleton";
import ErrorMessage from "@/components/ErrorMessage";
import { useAppStore } from "@/lib/store";
import { fetcher } from "@/lib/api";
import type { RecipeListItem, CategoryOut } from "@/lib/types";

const ITEMS_PER_PAGE = 20;

export default function CategoryPage({ params }: { params: { id: string } }) {
  const { lang } = useAppStore();
  const [category, setCategory] = useState<CategoryOut | null>(null);
  const [recipes, setRecipes] = useState<RecipeListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasMore, setHasMore] = useState(true);
  const [offset, setOffset] = useState(0);

  useEffect(() => {
    const loadCategory = async () => {
      try {
        const categories = await fetcher<CategoryOut[]>("/categories", { lang });
        const found = categories.find((c) => c.id === parseInt(params.id));
        setCategory(found || null);
      } catch (err) {
        console.error("[Category] Failed to load category:", err);
      }
    };
    loadCategory();
  }, [params.id, lang]);

  useEffect(() => {
    const loadRecipes = async () => {
      setLoading(true);
      setError(null);
      setOffset(0);
      setRecipes([]);
      
      try {
        const url = `/recipes?category_id=${params.id}&limit=${ITEMS_PER_PAGE}&offset=0`;
        const data = await fetcher<RecipeListItem[]>(url, { lang });
        setRecipes(data);
        setHasMore(data.length === ITEMS_PER_PAGE);
      } catch (err) {
        setError("Не удалось загрузить рецепты");
        console.error("[Category] Failed to load recipes:", err);
      } finally {
        setLoading(false);
      }
    };
    loadRecipes();
  }, [params.id, lang]);

  const loadMore = async () => {
    if (loadingMore || !hasMore) return;

    setLoadingMore(true);
    const newOffset = offset + ITEMS_PER_PAGE;

    try {
      const url = `/recipes?category_id=${params.id}&limit=${ITEMS_PER_PAGE}&offset=${newOffset}`;
      const data = await fetcher<RecipeListItem[]>(url, { lang });
      setRecipes((prev) => [...prev, ...data]);
      setOffset(newOffset);
      setHasMore(data.length === ITEMS_PER_PAGE);
    } catch (err) {
      console.error("[Category] Failed to load more recipes:", err);
    } finally {
      setLoadingMore(false);
    }
  };

  return (
    <>
      <TopBar title={category?.title || "Категория"} />
      <main className="max-w-screen-lg mx-auto px-4 py-6">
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
          <p className="text-center text-gray-600 dark:text-gray-400">
            Рецепты в этой категории не найдены.
          </p>
        )}
      </main>
    </>
  );
}
