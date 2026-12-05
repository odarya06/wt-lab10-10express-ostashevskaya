/**
 * WT-10. REST API на Express с подключением PostgreSQL.
 *
 * Предметная область — «Складской учёт» (товары).
 * Приложение использует существующую базу данных wt_lab8 из WT-7/WT-8.
 */

const express = require("express");
const pool = require("./db");

const app = express();
const port = Number(process.env.PORT) || 3000;
const host = "0.0.0.0";

// Список полей, которые отдаёт API. Порядок совпадает со схемой таблицы Products.
const PRODUCT_COLUMNS = `
    "Id",
    "Name",
    "Category",
    "Price",
    "IsAvailable",
    "CreatedAt",
    "Description"
`;

// ---------------------------------------------------------------------------
// Middleware
// ---------------------------------------------------------------------------

// Разбор JSON-тела запроса. Должен быть подключён до маршрутов,
// которые используют req.body.
app.use(express.json());

// Простое журналирование запросов: метод, URL, код ответа и время выполнения.
app.use((req, res, next) => {
  const startedAt = Date.now();

  res.on("finish", () => {
    const duration = Date.now() - startedAt;
    console.log(`${req.method} ${req.originalUrl} -> ${res.statusCode} (${duration} ms)`);
  });

  next();
});

// ---------------------------------------------------------------------------
// Вспомогательные функции
// ---------------------------------------------------------------------------

/**
 * Проверяет идентификатор из адреса маршрута.
 * Возвращает целое положительное число или null.
 */
function parseId(value) {
  const id = Number(value);
  return Number.isInteger(id) && id > 0 ? id : null;
}

/**
 * Проверяет тело запроса для создания и изменения товара.
 * Возвращает объект { value, errors }.
 */
function validateProduct(body) {
  const errors = [];
  const data = body && typeof body === "object" ? body : {};

  const name = typeof data.name === "string" ? data.name.trim() : "";
  const category = typeof data.category === "string" ? data.category.trim() : "";
  const price = Number(data.price);
  const isAvailable = data.isAvailable;
  const description =
    data.description === undefined || data.description === null
      ? null
      : String(data.description).trim();

  if (!name) {
    errors.push("name — обязательное поле");
  } else if (name.length > 100) {
    errors.push("name — не более 100 символов");
  }

  if (!category) {
    errors.push("category — обязательное поле");
  } else if (category.length > 50) {
    errors.push("category — не более 50 символов");
  }

  if (
    data.price === undefined ||
    data.price === null ||
    data.price === "" ||
    !Number.isFinite(price) ||
    price <= 0 ||
    price > 1_000_000
  ) {
    errors.push("price — число больше 0 и не больше 1 000 000");
  }

  if (typeof isAvailable !== "boolean") {
    errors.push("isAvailable — обязательное логическое значение (true/false)");
  }

  if (description !== null && description.length > 300) {
    errors.push("description — не более 300 символов");
  }

  return {
    errors,
    value: {
      name,
      category,
      price,
      isAvailable,
      description: description || null,
    },
  };
}

// ---------------------------------------------------------------------------
// Информационные маршруты
// ---------------------------------------------------------------------------

app.get("/", (req, res) => {
  res.type("text/plain; charset=utf-8").send("Express работает!");
});

app.get("/api/info", (req, res) => {
  res.json({
    application: "Web Technologies",
    technology: "Node.js + Express",
    database: "PostgreSQL",
    lab: "WT-10",
    version: "1.0.0",
    endpoints: [
      "GET /",
      "GET /api/info",
      "GET /api/db-test",
      "GET /api/products",
      "GET /api/products/:id",
      "GET /api/products/search?name=...",
      "POST /api/products",
      "PUT /api/products/:id",
      "DELETE /api/products/:id",
    ],
  });
});

// Тестовый маршрут: возвращает тело POST-запроса.
app.post("/api/test", (req, res) => {
  res.json({
    message: "Данные получены",
    data: req.body,
  });
});

// Проверка подключения к PostgreSQL.
app.get("/api/db-test", async (req, res) => {
  try {
    const result = await pool.query(`
      SELECT
        NOW() AS current_time,
        current_database() AS database,
        current_user AS db_user,
        version() AS version
    `);

    res.json(result.rows[0]);
  } catch (error) {
    console.error("DB-TEST ERROR:", error.message);
    res.status(500).json({
      error: "Ошибка подключения к базе данных",
    });
  }
});

// ---------------------------------------------------------------------------
// CRUD API: товары
// ---------------------------------------------------------------------------

// Получить список товаров.
app.get("/api/products", async (req, res) => {
  try {
    const result = await pool.query(`
      SELECT ${PRODUCT_COLUMNS}
      FROM "Products"
      ORDER BY "Id"
    `);

    res.json(result.rows);
  } catch (error) {
    console.error("GET PRODUCTS ERROR:", error.message);
    res.status(500).json({
      error: "Ошибка получения товаров",
    });
  }
});

// Поиск по названию. Маршрут объявлен до /api/products/:id,
// иначе Express воспримет слово "search" как идентификатор.
app.get("/api/products/search", async (req, res) => {
  try {
    const name = typeof req.query.name === "string" ? req.query.name.trim() : "";

    const result = await pool.query(
      `
        SELECT ${PRODUCT_COLUMNS}
        FROM "Products"
        WHERE "Name" ILIKE $1
        ORDER BY "Id"
      `,
      [`%${name}%`]
    );

    res.json(result.rows);
  } catch (error) {
    console.error("SEARCH PRODUCTS ERROR:", error.message);
    res.status(500).json({
      error: "Ошибка поиска",
    });
  }
});

// Получить товар по идентификатору.
app.get("/api/products/:id", async (req, res) => {
  const id = parseId(req.params.id);

  if (id === null) {
    return res.status(400).json({
      error: "Некорректный идентификатор товара",
    });
  }

  try {
    const result = await pool.query(
      `
        SELECT ${PRODUCT_COLUMNS}
        FROM "Products"
        WHERE "Id" = $1
      `,
      [id]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({
        error: "Товар не найден",
      });
    }

    res.json(result.rows[0]);
  } catch (error) {
    console.error("GET PRODUCT ERROR:", error.message);
    res.status(500).json({
      error: "Ошибка получения товара",
    });
  }
});

// Создать товар.
app.post("/api/products", async (req, res) => {
  const { value, errors } = validateProduct(req.body);

  if (errors.length > 0) {
    return res.status(400).json({
      error: "Некорректные данные товара",
      details: errors,
    });
  }

  try {
    const result = await pool.query(
      `
        INSERT INTO "Products"
        (
          "Name",
          "Category",
          "Price",
          "IsAvailable",
          "CreatedAt",
          "Description"
        )
        VALUES ($1, $2, $3, $4, NOW(), $5)
        RETURNING ${PRODUCT_COLUMNS}
      `,
      [value.name, value.category, value.price, value.isAvailable, value.description]
    );

    res.status(201).json(result.rows[0]);
  } catch (error) {
    console.error("CREATE PRODUCT ERROR:", error.message);
    res.status(500).json({
      error: "Ошибка создания товара",
    });
  }
});

// Изменить товар.
app.put("/api/products/:id", async (req, res) => {
  const id = parseId(req.params.id);

  if (id === null) {
    return res.status(400).json({
      error: "Некорректный идентификатор товара",
    });
  }

  const { value, errors } = validateProduct(req.body);

  if (errors.length > 0) {
    return res.status(400).json({
      error: "Некорректные данные товара",
      details: errors,
    });
  }

  try {
    const result = await pool.query(
      `
        UPDATE "Products"
        SET
          "Name" = $1,
          "Category" = $2,
          "Price" = $3,
          "IsAvailable" = $4,
          "Description" = $5
        WHERE "Id" = $6
        RETURNING ${PRODUCT_COLUMNS}
      `,
      [value.name, value.category, value.price, value.isAvailable, value.description, id]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({
        error: "Товар не найден",
      });
    }

    res.json(result.rows[0]);
  } catch (error) {
    console.error("UPDATE PRODUCT ERROR:", error.message);
    res.status(500).json({
      error: "Ошибка изменения товара",
    });
  }
});

// Удалить товар.
app.delete("/api/products/:id", async (req, res) => {
  const id = parseId(req.params.id);

  if (id === null) {
    return res.status(400).json({
      error: "Некорректный идентификатор товара",
    });
  }

  try {
    const result = await pool.query(
      `
        DELETE FROM "Products"
        WHERE "Id" = $1
        RETURNING ${PRODUCT_COLUMNS}
      `,
      [id]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({
        error: "Товар не найден",
      });
    }

    res.json({
      message: "Товар удалён",
      product: result.rows[0],
    });
  } catch (error) {
    console.error("DELETE PRODUCT ERROR:", error.message);
    res.status(500).json({
      error: "Ошибка удаления товара",
    });
  }
});

// ---------------------------------------------------------------------------
// Обработка ошибок
// ---------------------------------------------------------------------------

// Неизвестный маршрут.
app.use((req, res) => {
  res.status(404).json({
    error: "Маршрут не найден",
  });
});

// Обработчик ошибок Express.
app.use((error, req, res, next) => {
  if (error.type === "entity.parse.failed") {
    return res.status(400).json({
      error: "Некорректный JSON в теле запроса",
    });
  }

  if (error.type === "entity.too.large") {
    return res.status(413).json({
      error: "Слишком большое тело запроса",
    });
  }

  console.error("UNHANDLED ERROR:", error);
  res.status(500).json({
    error: "Внутренняя ошибка сервера",
  });
});

// ---------------------------------------------------------------------------
// Запуск сервера
// ---------------------------------------------------------------------------

if (require.main === module) {
  const server = app.listen(port, host, () => {
    console.log(`Server started on port ${port}`);
  });

  // Корректное завершение: закрываем HTTP-сервер и пул соединений PostgreSQL.
  async function shutdown(signal) {
    console.log(`${signal} received, shutting down...`);

    server.close(async () => {
      try {
        await pool.end();
      } finally {
        process.exit(0);
      }
    });

    setTimeout(() => process.exit(1), 10_000).unref();
  }

  process.on("SIGINT", () => shutdown("SIGINT"));
  process.on("SIGTERM", () => shutdown("SIGTERM"));
}

module.exports = app;
