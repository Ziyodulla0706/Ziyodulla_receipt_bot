"use client";

import { Suspense, useCallback, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import TopBar from "@/components/TopBar";
import RecipeCard from "@/components/RecipeCard";
import Skeleton from "@/components/Skeleton";
import SearchInput from "@/components/SearchInput";
import { useAppStore } from "@/lib/store";
import { fetcher } from "@/lib/api";
import type { RecipeListItem } from "@/lib/types";

function SearchPageContent() {
  const searchParams = useSearchParams();
  const { lang } = useAppStore();
  const [query, setQuery] = useState(searchParams.get("q") || "");
  const [results, setResults] = useState<RecipeListItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);

  const performSearch = useCallback(
    async (searchQuery: string) => {
      const trimmed = searchQuery.trim();
      
      if (!trimmed) {
        setResults([]);
        setSearched(false);
        return;
      }

      setLoading(true);
      try {
        const data = await fetcher<RecipeListItem[]>(
          `/search?q=${encodeURIComponent(trimmed)}`,
          { lang }
        );
        setResults(data);
        setSearched(true);
      } catch (err) {
        console.error("[Search] Failed to search:", err);
        setResults([]);
        setSearched(true);
      } finally {
        setLoading(false);
      }
    },
    [lang]
  );

  useEffect(() => {
    if (query) {
      const timeoutId = setTimeout(() => {
        performSearch(query);
      }, 400);

      return () => clearTimeout(timeoutId);
    } else {
      setResults([]);
      setSearched(false);
    }
  }, [query, performSearch]);

  const handleSearch = (newQuery: string) => {
    setQuery(newQuery);
    window.history.replaceState(
      {},
      "",
      newQuery ? `/search?q=${encodeURIComponent(newQuery)}` : "/search"
    );
  };

  return (
    <>
      <TopBar title="Поиск" />
      <main className="max-w-screen-lg mx-auto px-4 py-6 space-y-6">
        <section>
          <SearchInput
            onSearch={handleSearch}
            placeholder="Поиск рецептов..."
            autoFocus
          />
        </section>

        {loading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {[1, 2].map((i) => (
              <Skeleton key={i} />
            ))}
          </div>
        ) : searched ? (
          results.length > 0 ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {results.map((recipe) => (
                <RecipeCard key={recipe.id} recipe={recipe} />
              ))}
            </div>
          ) : (
            <p className="text-center text-gray-600 dark:text-gray-400">
              Ничего не найдено
            </p>
          )
        ) : (
          <p className="text-center text-gray-500 dark:text-gray-500">
            Введите запрос для поиска рецептов
          </p>
        )}
      </main>
    </>
  );
}

export default function SearchPage() {
  return (
    <Suspense fallback={<main className="max-w-screen-lg mx-auto px-4 py-6"><Skeleton /></main>}>
      <SearchPageContent />
    </Suspense>
  );
}
