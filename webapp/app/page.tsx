"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import TopBar from "@/components/TopBar";
import RecipeCard from "@/components/RecipeCard";
import Skeleton from "@/components/Skeleton";
import SearchInput from "@/components/SearchInput";
import { useAppStore } from "@/lib/store";
import { initTelegramWebApp, getInitData } from "@/lib/telegram";
import { verifyTelegramWebApp } from "@/lib/auth";
import { fetcher } from "@/lib/api";
import type { RecipeListItem, CategoryOut } from "@/lib/types";

export default function HomePage() {
  const router = useRouter();
  const { lang, auth, setAuth, setInitData } = useAppStore();
  const [popularRecipes, setPopularRecipes] = useState<RecipeListItem[]>([]);
  const [categories, setCategories] = useState<CategoryOut[]>([]);
  const [loading, setLoading] = useState(true);
  const [authWarning, setAuthWarning] = useState(false);

  useEffect(() => {
    initTelegramWebApp();

    const initData = getInitData();
    if (initData) {
      setInitData(initData);
      // Save to localStorage for API calls
      window.localStorage.setItem("tg_init_data", initData);
      
      verifyTelegramWebApp(initData).then((authState) => {
        setAuth(authState);
        if (!authState.ok) {
          setAuthWarning(true);
        }
      });
    } else {
      console.warn("[Home] No initData found — running outside Telegram?");
    }
  }, [setAuth, setInitData]);

  useEffect(() => {
    const loadData = async () => {
      setLoading(true);
      try {
        const [recipesData, categoriesData] = await Promise.all([
          fetcher<RecipeListItem[]>("/recipes?limit=10", { lang }),
          fetcher<CategoryOut[]>("/categories", { lang }),
        ]);
        setPopularRecipes(recipesData);
        setCategories(categoriesData);
      } catch (err) {
        console.error("[Home] Failed to load data:", err);
      } finally {
        setLoading(false);
      }
    };
    loadData();
  }, [lang]);

  const handleSearch = (query: string) => {
    if (query) {
      router.push(`/search?q=${encodeURIComponent(query)}`);
    } else {
      router.push("/search");
    }
  };

  return (
    <>
      <TopBar title="Рецепты" />
      <main className="max-w-screen-lg mx-auto px-4 py-6 space-y-6">
        {authWarning && (
          <div className="p-4 bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 rounded-lg">
            <p className="text-sm text-yellow-800 dark:text-yellow-200">
              ⚠️ Аутентификация не прошла. Некоторые функции могут быть
              недоступны.
            </p>
          </div>
        )}

        <section>
          <SearchInput onSearch={handleSearch} />
        </section>

        {categories.length > 0 && (
          <section>
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-3">
              Категории
            </h2>
            <div className="flex gap-2 overflow-x-auto pb-2 scrollbar-hide">
              {categories.map((cat) => (
                <a
                  key={cat.id}
                  href={`/category/${cat.id}`}
                  className="px-4 py-2 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-full text-sm font-medium text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 whitespace-nowrap transition-colors"
                >
                  {cat.title}
                </a>
              ))}
            </div>
          </section>
        )}

        <section>
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-3">
            Популярное
          </h2>
          {loading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {[1, 2, 3, 4].map((i) => (
                <Skeleton key={i} />
              ))}
            </div>
          ) : popularRecipes.length > 0 ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {popularRecipes.map((recipe) => (
                <RecipeCard key={recipe.id} recipe={recipe} />
              ))}
            </div>
          ) : (
            <p className="text-gray-600 dark:text-gray-400">
              Рецепты не найдены.
            </p>
          )}
        </section>
      </main>
    </>
  );
}
