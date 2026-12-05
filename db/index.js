/**
 * Модуль подключения к PostgreSQL.
 *
 * Для подключения используется пул соединений Pool: он переиспользует
 * открытые соединения и ограничивает их количество.
 *
 * Строка подключения берётся из переменной окружения DATABASE_URL.
 * Локально можно указать её в файле .env (см. .env.example).
 */

require("dotenv").config();

const { Pool, types } = require("pg");

// pg по умолчанию возвращает numeric (OID 1700) строкой, чтобы не терять
// точность. Для цен numeric(12,2) удобнее отдавать в JSON числом.
types.setTypeParser(1700, (value) => Number(value));

const connectionString =
  process.env.DATABASE_URL ||
  "postgresql://postgres:postgres@localhost:5432/wt_lab8";

// Render: внутренняя строка подключения работает без SSL,
// внешняя (для локального запуска) требует SSL. Включается флагом DATABASE_SSL.
const useSsl =
  process.env.DATABASE_SSL === "true" ||
  /[?&]sslmode=require/.test(connectionString);

const pool = new Pool({
  connectionString,
  max: Number(process.env.PGPOOL_MAX) || 10,
  idleTimeoutMillis: 30_000,
  connectionTimeoutMillis: 5_000,
  ...(useSsl ? { ssl: { rejectUnauthorized: false } } : {}),
});

// Ошибки простаивающих соединений не должны аварийно завершать процесс.
pool.on("error", (error) => {
  console.error("Unexpected PostgreSQL pool error:", error.message);
});

module.exports = pool;
