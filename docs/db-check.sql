-- WT-10. Проверка данных в PostgreSQL после операций API.
--
-- Запуск:
--   psql "$DATABASE_URL" -f docs/db-check.sql

\echo 'Структура таблицы Products:'
\d "Products"

\echo 'Все товары:'
SELECT
    "Id",
    "Name",
    "Category",
    "Price",
    "IsAvailable",
    "CreatedAt",
    "Description"
FROM "Products"
ORDER BY "Id";

\echo 'Количество товаров по категориям:'
SELECT
    "Category",
    COUNT(*) AS "Count",
    MIN("Price") AS "MinPrice",
    MAX("Price") AS "MaxPrice"
FROM "Products"
GROUP BY "Category"
ORDER BY "Category";
