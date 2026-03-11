import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Recipes | Рецепты",
  description: "Telegram WebApp с рецептами на русском и узбекском языках",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ru">
      <head>
        <script src="https://telegram.org/js/telegram-web-app.js" async />
      </head>
      <body className="antialiased min-h-screen bg-gray-50 dark:bg-gray-950">
        {children}
      </body>
    </html>
  );
}
