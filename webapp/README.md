# Recipes WebApp

Telegram Mini App (WebApp) для платформы рецептов на **Next.js 14** с **App Router**, **TypeScript**, **TailwindCSS**, и **Zustand**.

---

## Функции

- **Telegram WebApp SDK**: автоматическая инициализация `Telegram.WebApp.ready()` + `expand()`
- **Аутентификация**: отправляет `initData` на backend `/auth/telegram-webapp/verify` и сохраняет `telegram_id` + `user_id` в Zustand store
- **Мультиязычность**: переключение между RU/UZ через `LanguageSwitch`, автоматическая передача `lang` параметра в API
- **Адаптивный UI**: минималистичный дизайн под мобильные экраны, поддержка тёмной темы
- **Поиск**: debounced search (400ms) по рецептам
- **Пагинация**: кнопка "Загрузить ещё" для категорий
- **Детальная карточка**: полный рецепт с ингредиентами и шагами

---

## Структура

```
webapp/
├── app/
│   ├── layout.tsx          — корневой layout с Telegram SDK
│   ├── page.tsx            — главная (поиск + категории + популярное)
│   ├── recipe/[id]/page.tsx   — детальная карточка рецепта
│   ├── category/[id]/page.tsx — рецепты категории с пагинацией
│   ├── search/page.tsx        — поиск с debounce
│   └── globals.css
├── components/
│   ├── TopBar.tsx          — хедер с названием + переключатель языка
│   ├── LanguageSwitch.tsx  — кнопки RU/UZ
│   ├── RecipeCard.tsx      — карточка рецепта
│   ├── SearchInput.tsx     — поле поиска с submit
│   ├── ErrorMessage.tsx    — компонент ошибки
│   └── Skeleton.tsx        — skeleton loader
├── lib/
│   ├── types.ts            — все TypeScript типы
│   ├── telegram.ts         — утилиты для window.Telegram.WebApp
│   ├── auth.ts             — verifyTelegramWebApp
│   ├── api.ts              — универсальный fetcher с auto-lang
│   └── store.ts            — Zustand store (lang, auth)
├── public/
├── .env.example
├── package.json
└── README.md
```

---

## Установка

```bash
cd webapp

# Установка зависимостей
npm install

# Копируем .env
cp .env.example .env.local
```

Отредактируй `.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_DEFAULT_LANG=ru
```

---

## Запуск

```bash
# Development
npm run dev

# Production build
npm run build
npm start
```

WebApp будет доступен на `http://localhost:3000`.

---

## Страницы

### 1. Главная (`/`)

- Строка поиска (переход на `/search?q=...`)
- Блок "Категории" (горизонтальный скролл)
- Блок "Популярное" (первые 10 рецептов)
- RecipeCard с фото, названием, временем, сложностью, порциями

### 2. Категория (`/category/[id]`)

- Список рецептов по `category_id`
- Пагинация: кнопка "Загрузить ещё" (по 20 рецептов)
- Skeleton loading

### 3. Поиск (`/search`)

- Поле ввода с автоматическим debounce 400ms
- `GET /search?lang=&q=`
- Если `q` пустой — не делает запросов
- Показывает "Ничего не найдено" если результатов нет

### 4. Карточка рецепта (`/recipe/[id]`)

- Изображение, название, описание
- Статистика: время, сложность, порции, подготовка
- Секция "Ингредиенты" списком (name + qty unit + note)
- Секция "Приготовление" нумерованный список шагов
- Кнопка "Назад" (`router.back()`)
- Обработка 404

---

## API

Все запросы идут через `lib/api.ts` → `fetcher<T>(endpoint, options)`:

```typescript
const recipes = await fetcher<RecipeListItem[]>("/recipes?limit=10", { lang });
```

Автоматически добавляет `?lang=ru|uz`.

Используемые эндпоинты:

| Endpoint | Описание |
|---|---|
| `GET /categories?lang=` | Список категорий |
| `GET /recipes?lang=&category_id=&limit=&offset=` | Список рецептов |
| `GET /recipes/{id}?lang=` | Детальная карточка |
| `GET /search?lang=&q=` | Поиск |
| `POST /auth/telegram-webapp/verify` | Верификация initData |

---

## Состояние (Zustand)

```typescript
const { lang, auth, setLang, setAuth } = useAppStore();
```

- `lang: "ru" | "uz"` — текущий язык
- `auth: { ok, telegram_id, user_id }` — результат верификации

---

## UX улучшения

✅ Skeleton loaders на время загрузки  
✅ Обработка ошибок (ErrorMessage компонент)  
✅ Debounce для поиска (400ms)  
✅ Кнопка "Назад" на детальной странице  
✅ Пагинация для категорий  
✅ Адаптивная сетка (1 колонка mobile, 2 колонки desktop)  
✅ Тёмная/светлая тема

---

## Где менять API URL

Файл `.env.local` (или `.env`):

```env
NEXT_PUBLIC_API_BASE_URL=https://your-production-api.com
```

Перезапусти dev-сервер после изменения.

---

## Что работает

- ✅ Главная страница с категориями и популярными рецептами
- ✅ Детальная карточка рецепта с ингредиентами и шагами
- ✅ Страница категории с пагинацией
- ✅ Поиск с debounce
- ✅ Переключение языков RU/UZ
- ✅ Telegram WebApp интеграция
- ✅ Аутентификация через backend

---

## Что можно добавить дальше

- Избранное (POST на backend с `user_id`)
- Список покупок
- Фильтры (сложность, время приготовления)
- Корректировка UI под Telegram theme colors (`window.Telegram.WebApp.themeParams`)
- Поделиться рецептом
