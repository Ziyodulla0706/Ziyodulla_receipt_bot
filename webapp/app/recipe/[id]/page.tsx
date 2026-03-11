"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import TopBar from "@/components/TopBar";
import Skeleton from "@/components/Skeleton";
import ErrorMessage from "@/components/ErrorMessage";
import FavoriteButton from "@/components/FavoriteButton";
import { useAppStore } from "@/lib/store";
import { fetcher, fetcherAuth } from "@/lib/api";
import { scaleQty, formatQty } from "@/lib/quantity";
import type { RecipeDetail } from "@/lib/types";

export default function RecipePage({ params }: { params: { id: string } }) {
  const router = useRouter();
  const { lang, initData } = useAppStore();
  const [recipe, setRecipe] = useState<RecipeDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedServings, setSelectedServings] = useState<number>(1);
  const [addingToCart, setAddingToCart] = useState(false);
  const [cartSuccess, setCartSuccess] = useState<string | null>(null);

  useEffect(() => {
    const loadRecipe = async () => {
      setLoading(true);
      setError(null);

      try {
        const data = await fetcher<RecipeDetail>(`/recipes/${params.id}`, {
          lang,
        });
        setRecipe(data);
        setSelectedServings(data.servings_default);
      } catch (err: any) {
        console.error("[Recipe] Failed to load recipe:", err);
        setError(
          err.message?.includes("404")
            ? "Рецепт не найден"
            : "Не удалось загрузить рецепт"
        );
      } finally {
        setLoading(false);
      }
    };
    loadRecipe();
  }, [params.id, lang]);

  const multiplier = recipe ? selectedServings / recipe.servings_default : 1;

  const handleAddToShoppingList = async () => {
    if (!recipe) return;
    
    if (!initData) {
      alert("Откройте через Telegram для использования списка покупок");
      return;
    }

    setAddingToCart(true);
    setCartSuccess(null);
    try {
      const roundedMultiplier = Math.abs(1 - multiplier) < 0.01 ? 1.0 : multiplier;
      const data = await fetcherAuth<{ added_count: number }>(
        `/shopping-list/add-from-recipe/${recipe.id}?multiplier=${roundedMultiplier}`,
        { method: "POST" }
      );
      setCartSuccess(`Добавлено ингредиентов: ${data.added_count}`);
      setTimeout(() => setCartSuccess(null), 3000);
    } catch (err) {
      console.error("[Recipe] Failed to add to shopping list:", err);
      alert("Не удалось добавить в список покупок");
    } finally {
      setAddingToCart(false);
    }
  };

  if (loading) {
    return (
      <>
        <TopBar />
        <main className="max-w-screen-lg mx-auto px-4 py-6">
          <Skeleton />
          <div className="mt-6 space-y-3">
            <Skeleton />
            <Skeleton />
          </div>
        </main>
      </>
    );
  }

  if (error || !recipe) {
    return (
      <>
        <TopBar />
        <main className="max-w-screen-lg mx-auto px-4 py-6">
          <ErrorMessage message={error || "Рецепт не найден"} />
          <div className="mt-4">
            <button
              onClick={() => router.back()}
              className="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-900 dark:text-white rounded-lg hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
            >
              ← Назад
            </button>
          </div>
        </main>
      </>
    );
  }

  return (
    <>
      <TopBar title={recipe.title} />
      <main className="max-w-screen-lg mx-auto px-4 py-6 space-y-6">
        <button
          onClick={() => router.back()}
          className="flex items-center gap-2 text-blue-600 dark:text-blue-400 hover:underline"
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

        <section>
          {recipe.image_url ? (
            <img
              src={recipe.image_url}
              alt={recipe.title}
              className="w-full h-64 sm:h-80 object-cover rounded-lg"
            />
          ) : (
            <div className="w-full h-64 sm:h-80 bg-gray-200 dark:bg-gray-700 rounded-lg flex items-center justify-center">
              <svg
                className="w-24 h-24 text-gray-400 dark:text-gray-600"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
                />
              </svg>
            </div>
          )}
        </section>

        <section>
          <div className="flex items-start justify-between gap-4">
            <div className="flex-1">
              <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 dark:text-white mb-3">
                {recipe.title}
              </h1>
              {recipe.description && (
                <p className="text-gray-700 dark:text-gray-300">
                  {recipe.description}
                </p>
              )}
            </div>
            <div className="flex-shrink-0">
              <FavoriteButton recipeId={recipe.id} size="lg" />
            </div>
          </div>
        </section>

        <section className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          <div className="flex flex-col items-center p-4 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
            <svg
              className="w-6 h-6 text-gray-600 dark:text-gray-400 mb-2"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"
              />
            </svg>
            <span className="text-sm text-gray-600 dark:text-gray-400">
              Приготовление
            </span>
            <span className="text-lg font-semibold text-gray-900 dark:text-white">
              {recipe.prep_time_min + recipe.cook_time_min} мин
            </span>
          </div>

          <div className="flex flex-col items-center p-4 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
            <span className="text-2xl mb-2">⭐</span>
            <span className="text-sm text-gray-600 dark:text-gray-400">
              Сложность
            </span>
            <span className="text-lg font-semibold text-gray-900 dark:text-white">
              {recipe.difficulty}/5
            </span>
          </div>

          <div className="flex flex-col items-center p-4 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
            <svg
              className="w-6 h-6 text-gray-600 dark:text-gray-400 mb-2"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"
              />
            </svg>
            <span className="text-sm text-gray-600 dark:text-gray-400">
              Порций
            </span>
            <span className="text-lg font-semibold text-gray-900 dark:text-white">
              {recipe.servings_default}
            </span>
          </div>

          <div className="flex flex-col items-center p-4 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
            <svg
              className="w-6 h-6 text-gray-600 dark:text-gray-400 mb-2"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
              />
            </svg>
            <span className="text-sm text-gray-600 dark:text-gray-400">
              Подготовка
            </span>
            <span className="text-lg font-semibold text-gray-900 dark:text-white">
              {recipe.prep_time_min} мин
            </span>
          </div>
        </section>

        <section className="bg-blue-50 dark:bg-blue-900/20 p-4 rounded-lg flex items-center justify-between">
          <div>
            <span className="text-sm text-blue-800 dark:text-blue-200 font-medium">
              Настроить порции
            </span>
            <div className="flex items-center gap-4 mt-1">
              <button
                onClick={() => setSelectedServings(Math.max(1, selectedServings - 1))}
                className="w-10 h-10 flex items-center justify-center bg-white dark:bg-gray-800 border border-blue-200 dark:border-blue-800 rounded-full text-blue-600 dark:text-blue-400 text-2xl"
              >
                −
              </button>
              <span className="text-xl font-bold text-gray-900 dark:text-white w-8 text-center">
                {selectedServings}
              </span>
              <button
                onClick={() => setSelectedServings(Math.min(20, selectedServings + 1))}
                className="w-10 h-10 flex items-center justify-center bg-white dark:bg-gray-800 border border-blue-200 dark:border-blue-800 rounded-full text-blue-600 dark:text-blue-400 text-2xl"
              >
                +
              </button>
            </div>
          </div>
          {selectedServings !== recipe.servings_default && (
            <div className="text-right text-xs text-blue-600 dark:text-blue-400">
              <p>Оригинал: {recipe.servings_default}</p>
              <p>Множитель: x{multiplier.toFixed(2)}</p>
            </div>
          )}
        </section>

        <section>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-bold text-gray-900 dark:text-white">
              Ингредиенты
            </h2>
          </div>
          <ul className="space-y-2">
            {recipe.ingredients.map((ing, idx) => {
              const scaled = scaleQty(ing.qty, multiplier);
              return (
                <li
                  key={idx}
                  className="flex items-start gap-3 p-3 bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700"
                >
                  <span className="flex-shrink-0 w-2 h-2 mt-2 bg-blue-600 rounded-full"></span>
                  <div className="flex-1 flex justify-between gap-4">
                    <div>
                      <span className="font-medium text-gray-900 dark:text-white">
                        {ing.name}
                      </span>
                      {ing.note && (
                        <p className="text-xs text-gray-500 dark:text-gray-500 mt-0.5">
                          {ing.note}
                        </p>
                      )}
                    </div>
                    <div className="text-right whitespace-nowrap">
                      <span className="font-semibold text-gray-900 dark:text-white">
                        {formatQty(scaled, ing.unit)}
                      </span>
                      {ing.unit && (
                        <span className="text-sm text-gray-600 dark:text-gray-400 ml-1">
                          {ing.unit}
                        </span>
                      )}
                    </div>
                  </div>
                </li>
              );
            })}
          </ul>
        </section>

        <section className="sticky bottom-6 z-40 px-4 sm:px-0">
          <button
            onClick={handleAddToShoppingList}
            disabled={addingToCart}
            className={`w-full py-4 rounded-xl shadow-lg font-bold text-lg transition-all flex items-center justify-center gap-3 ${
              cartSuccess
                ? "bg-green-600 text-white"
                : "bg-blue-600 hover:bg-blue-700 text-white"
            } disabled:bg-gray-400`}
          >
            {addingToCart ? (
              <>
                <svg className="animate-spin h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Загрузка...
              </>
            ) : cartSuccess ? (
              <>
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
                {cartSuccess}
              </>
            ) : (
              <>
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z" />
                </svg>
                Добавить в список покупок ({selectedServings} порц.)
              </>
            )}
          </button>
        </section>

        <section>
          <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">
            Приготовление
          </h2>
          <ol className="space-y-4">
            {recipe.steps.map((step, idx) => (
              <li key={idx} className="flex gap-4">
                <span className="flex-shrink-0 w-8 h-8 flex items-center justify-center bg-blue-600 text-white font-bold rounded-full">
                  {idx + 1}
                </span>
                <p className="flex-1 text-gray-700 dark:text-gray-300 pt-1">
                  {step}
                </p>
              </li>
            ))}
          </ol>
        </section>
      </main>
    </>
  );
}
