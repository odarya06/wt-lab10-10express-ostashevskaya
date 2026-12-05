# WT-10. REST API на Express с подключением PostgreSQL

Серверное приложение на Node.js и Express, которое предоставляет CRUD REST API
для товаров и работает с существующей базой данных PostgreSQL из лабораторных
работ WT-7/WT-8. Предметная область — «Складской учёт», основная сущность —
`Product` (товар).

## Возможности

- маршрутизация Express (`app.get`, `app.post`, `app.put`, `app.delete`);
- middleware `express.json()` для разбора JSON-тела запроса;
- журналирование запросов;
- подключение PostgreSQL через пакет `pg` и пул соединений `Pool`;
- параметризованные SQL-запросы (`$1`, `$2`, ...) без конкатенации строк;
- CRUD-операции с товарами;
- поиск по наименованию без учёта регистра (`ILIKE`);
- валидация входных данных и корректные HTTP-коды (200, 201, 400, 404, 500);
- обработка неизвестных маршрутов и ошибок JSON;
- запуск локально, в Docker и на Render.

## Архитектура

```
Клиент (curl, Postman, браузер)
        ↓
Express
        ↓
REST API
        ↓
pg / Pool
        ↓
PostgreSQL
```

## Структура проекта

```
wt-lab10-10express-ostashevskaya/
├── db/
│   ├── index.js          пул соединений PostgreSQL
│   ├── schema.sql        подготовка существующей таблицы Products
│   └── seed.sql          начальные данные для чистой базы (необязательно)
├── docs/
│   ├── api-test.sh       сценарий проверки API
│   └── otchet/           отчёт по лабораторной работе
├── app.js                Express-приложение и все маршруты
├── package.json
├── package-lock.json
├── .env.example
├── .gitignore
├── Dockerfile            локальный запуск в контейнере
├── docker-compose.yml    PostgreSQL + API для локальной проверки
└── render.yaml           описание Web Service для Render
```

## Требования

- Node.js 18 или новее (проверено на Node.js 22);
- npm;
- PostgreSQL 16 (существующая база `wt_lab8` из WT-7/WT-8);
- для локальной проверки без установленного PostgreSQL — Docker.

## Быстрый запуск в Docker

Самый простой способ проверить работу без установки Node.js и PostgreSQL:

```bash
docker compose up --build
```

При первом запуске PostgreSQL выполняет `db/schema.sql` и `db/seed.sql`.
Приложение будет доступно по адресу <http://localhost:3000>.

Остановить контейнеры:

```bash
docker compose down
```

Удалить и контейнеры, и данные базы:

```bash
docker compose down -v
```

> В этом окружении плагин `docker compose` может отсутствовать. Тогда контейнеры
> можно запустить вручную — команды приведены в разделе «Ручной запуск».

## Ручной запуск

### 1. Установить зависимости

```bash
npm install
```

### 2. Подготовить переменные окружения

```bash
cp .env.example .env
```

В `.env` указать строку подключения к своей базе данных:

```dotenv
DATABASE_URL=postgresql://postgres:ВАШ_ПАРОЛЬ@localhost:5432/wt_lab8
```

Файл `.env` добавлен в `.gitignore` и не попадает в Git.

### 3. Подготовить таблицу Products

Если база данных осталась от WT-7/WT-8, в ней уже есть товары, но может не быть
поля `CreatedAt`, а старые поля (`Sku`, `Supplier`, `Quantity`, `ReceivedAt`,
`Warehouse`) объявлены как `NOT NULL` без значений по умолчанию. Скрипт
`db/schema.sql` приводит таблицу к схеме WT-10, не удаляя данные:

```bash
psql "$DATABASE_URL" -f db/schema.sql
```

Скрипт идемпотентен: его можно запускать повторно.

Если база пустая и нужны демонстрационные товары:

```bash
psql "$DATABASE_URL" -f db/seed.sql
```

### 4. Запустить приложение

```bash
npm start
```

Приложение слушает `0.0.0.0` и порт из переменной `PORT` (по умолчанию `3000`):

- <http://localhost:3000>
- <http://localhost:3000/api/info>
- <http://localhost:3000/api/products>

Для разработки с автоматическим перезапуском:

```bash
npm run dev
```

## Переменные окружения

| Переменная | Назначение | Значение по умолчанию |
|---|---|---|
| `DATABASE_URL` | строка подключения к PostgreSQL | `postgresql://postgres:postgres@localhost:5432/wt_lab8` |
| `DATABASE_SSL` | `true` для внешнего PostgreSQL, требующего SSL | не задана |
| `PORT` | порт HTTP-сервера | `3000` |
| `PGPOOL_MAX` | максимальное число соединений в пуле | `10` |

## API

| Метод | URL | Назначение | Успешный код |
|---|---|---|---|
| GET | `/` | проверка работы сервера | 200 |
| GET | `/api/info` | информация о приложении | 200 |
| GET | `/api/db-test` | проверка подключения к PostgreSQL | 200 |
| GET | `/api/products` | список товаров | 200 |
| GET | `/api/products/:id` | товар по идентификатору | 200 |
| GET | `/api/products/search?name=ноутбук` | поиск по наименованию | 200 |
| POST | `/api/products` | создание товара | 201 |
| PUT | `/api/products/:id` | изменение товара | 200 |
| DELETE | `/api/products/:id` | удаление товара | 200 |
| POST | `/api/test` | эхо JSON-тела запроса | 200 |

### Примеры запросов

```bash
# Информация о приложении
curl http://localhost:3000/api/info

# Проверка базы данных
curl http://localhost:3000/api/db-test

# Список товаров
curl http://localhost:3000/api/products

# Один товар
curl http://localhost:3000/api/products/1

# Поиск
curl --get --data-urlencode "name=ноутбук" \
  http://localhost:3000/api/products/search
```

Создание товара:

```bash
curl -X POST http://localhost:3000/api/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Клавиатура",
    "category": "Аксессуары",
    "price": 150,
    "isAvailable": true,
    "description": "Механическая клавиатура"
  }'
```

Ответ `201 Created`:

```json
{
  "Id": 7,
  "Name": "Клавиатура",
  "Category": "Аксессуары",
  "Price": 150,
  "IsAvailable": true,
  "CreatedAt": "2026-12-05T21:50:41.170Z",
  "Description": "Механическая клавиатура"
}
```

Изменение товара:

```bash
curl -X PUT http://localhost:3000/api/products/7 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Клавиатура Pro",
    "category": "Аксессуары",
    "price": 220,
    "isAvailable": true,
    "description": "Обновлённое описание"
  }'
```

Удаление товара:

```bash
curl -X DELETE http://localhost:3000/api/products/7
```

### Валидация

При создании и изменении товара проверяются:

- `name` — непустая строка не длиннее 100 символов;
- `category` — непустая строка не длиннее 50 символов;
- `price` — число больше 0 и не больше 1 000 000;
- `isAvailable` — логическое значение `true` или `false`;
- `description` — необязательная строка не длиннее 300 символов.

При ошибке возвращается `400 Bad Request`:

```json
{
  "error": "Некорректные данные товара",
  "details": [
    "name — обязательное поле",
    "category — обязательное поле"
  ]
}
```

### Коды ответов

| Код | Когда возвращается |
|---|---|
| 200 | успешное получение, изменение или удаление |
| 201 | товар создан |
| 400 | некорректные данные или идентификатор |
| 404 | товар или маршрут не найден |
| 500 | ошибка базы данных или сервера |

## Проверка API

Скрипт `docs/api-test.sh` последовательно проверяет все маршруты, включая
создание, изменение, удаление, поиск, валидацию и обработку 404:

```bash
BASE_URL=http://localhost:3000 bash docs/api-test.sh
```

Фактический вывод сохранён в `docs/api-test-local.txt`. Для проверки данных
непосредственно в PostgreSQL используется `docs/db-check.sql`.

## Публикация на Render

1. Создать репозиторий на GitHub и отправить проект:

   ```bash
   git init
   git add .
   git commit -m "Create Express PostgreSQL API"
   git branch -M main
   git remote add origin https://github.com/odarya06/wt-lab10-10express-ostashevskaya.git
   git push -u origin main
   ```

2. В Render создать **Web Service** и подключить репозиторий.
3. Указать:
   - Build Command — `npm install`;
   - Start Command — `npm start`.
4. Добавить переменную окружения `DATABASE_URL` со строкой подключения
   к PostgreSQL, созданному в WT-7/WT-8. Значение хранится только в настройках
   Render и не попадает в репозиторий.
5. Если используется внешняя строка подключения (не внутренняя Render),
   добавить `DATABASE_SSL=true`.
6. Запустить Deploy и проверить:
   - `https://имя-приложения.onrender.com/api/info`;
   - `https://имя-приложения.onrender.com/api/products`.

Файл `render.yaml` содержит описание Web Service и переменной `DATABASE_URL`
(`sync: false`), поэтому его можно использовать как Blueprint.

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/odarya06/wt-lab10-10express-ostashevskaya)

При развёртывании через Blueprint Render запросит значение `DATABASE_URL` —
укажите строку подключения к PostgreSQL из WT-7/WT-8.

## Отчёт и материалы проверки

- отчёт: `docs/otchet/wt-lab10-ostashevskaya.docx`;
- PDF-версия отчёта: `docs/otchet/wt-lab10-ostashevskaya.pdf`;
- протокол проверки API: `docs/api-test-local.txt`;
- проверка данных в PostgreSQL: `docs/db-check-local.txt`;
- проверка цепочки HTTP → Express → SQL → PostgreSQL:
  `docs/db-crud-demo-local.txt`;
- скриншоты кода и вывода команд: `docs/screenshots/`.

## Ссылки

- GitHub: <https://github.com/odarya06/wt-lab10-10express-ostashevskaya>
- Render: добавляется после создания Web Service

## Используемые технологии

Node.js, npm, Express, JavaScript, HTTP, REST API, PostgreSQL, SQL, pg, Git,
GitHub, Render.
