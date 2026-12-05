-- WT-10. Начальные данные для чистой базы (необязательно).
--
-- Для существующей базы WT-7/WT-8 этот файл не нужен: товары уже есть.
-- Скрипт добавляет данные только тогда, когда таблица Products пуста.
--
-- Запуск:
--   psql "$DATABASE_URL" -f db/seed.sql

INSERT INTO "Products"
    ("Name", "Category", "Price", "IsAvailable", "CreatedAt", "Description")
SELECT *
FROM (VALUES
    ('Ноутбук Lenovo ThinkPad E14', 'Компьютеры', 2899.00, true,
     now() - interval '8 days',
     '14-дюймовый ноутбук для офисной работы: Core i5, 16 ГБ ОЗУ, SSD 512 ГБ.'),
    ('Беспроводная мышь Logitech M185', 'Аксессуары', 79.00, true,
     now() - interval '10 days',
     'Компактная беспроводная мышь с USB-приёмником.'),
    ('Офисное кресло ErgoLine Comfort', 'Мебель', 529.00, true,
     now() - interval '15 days',
     'Эргономичное кресло с регулировкой высоты и поддержкой поясницы.'),
    ('Монитор Dell UltraSharp 27"', 'Компьютеры', 1099.00, false,
     now() - interval '20 days',
     'IPS-монитор 27 дюймов, разрешение QHD, подключение USB-C.'),
    ('Бумага офисная А4, 500 листов', 'Расходники', 12.90, true,
     now() - interval '3 days',
     'Белая офисная бумага плотностью 80 г/м².'),
    ('Стеллаж складской металлический', 'Мебель', 249.00, true,
     now() - interval '30 days',
     'Разборный металлический стеллаж, 4 полки, нагрузка до 400 кг.')
) AS seed("Name", "Category", "Price", "IsAvailable", "CreatedAt", "Description")
WHERE NOT EXISTS (SELECT 1 FROM "Products");
