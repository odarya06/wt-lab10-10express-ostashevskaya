#!/usr/bin/env python3
"""Сборка отчёта по лабораторной работе WT-10 в формате DOCX."""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image

BASE_DIR = Path(__file__).resolve().parents[2]
SCREENSHOTS = BASE_DIR / "docs" / "screenshots"
REPORT_DIR = BASE_DIR / "docs" / "otchet"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

BODY_WIDTH = Cm(16.5)
GITHUB_URL = "https://github.com/odarya06/wt-lab10-10express-ostashevskaya"

doc = Document()

# ---------------------------------------------------------------------------
# Параметры страницы и стили
# ---------------------------------------------------------------------------
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.left_margin = Cm(3)
section.right_margin = Cm(1.5)
section.top_margin = Cm(2)
section.bottom_margin = Cm(2)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(14)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.first_line_indent = Cm(1.25)
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)


def add_style(name, font="Times New Roman", size=14, bold=False, italic=False,
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.5, first=Cm(1.25),
              before=0, after=0):
    style = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    style.base_style = doc.styles["Normal"]
    style.font.name = font
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    style.element.rPr.rFonts.set(qn("w:eastAsia"), font)
    pf = style.paragraph_format
    pf.alignment = align
    pf.line_spacing = line
    pf.first_line_indent = first
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    return style


heading = add_style("SectionHeading", size=15, bold=True,
                    align=WD_ALIGN_PARAGRAPH.CENTER, first=Cm(0),
                    before=12, after=12)
heading.paragraph_format.keep_with_next = True
heading.paragraph_format.outline_level = 1

caption = add_style("CaptionText", size=12, bold=True,
                    align=WD_ALIGN_PARAGRAPH.CENTER, line=1.0,
                    first=Cm(0), after=12)
caption.paragraph_format.keep_together = True

code_style = add_style("CodeBlock", font="Consolas", size=9, line=1.0,
                       align=WD_ALIGN_PARAGRAPH.LEFT, first=Cm(0),
                       before=0, after=0)
code_style.paragraph_format.keep_together = True

log_style = add_style("LogBlock", font="Consolas", size=7.5, line=1.0,
                      align=WD_ALIGN_PARAGRAPH.LEFT, first=Cm(0),
                      before=0, after=0)
log_style.paragraph_format.keep_together = True

table_text = add_style("TableText", size=11, line=1.0,
                       align=WD_ALIGN_PARAGRAPH.LEFT, first=Cm(0),
                       before=0, after=0)
table_text.paragraph_format.keep_together = True


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------
def para(text="", lead=None, style=None, align=None, first=None, bold=None,
         size=None, space_before=None, space_after=None):
    p = doc.add_paragraph(style=style or "Normal")
    if lead:
        r = p.add_run(lead)
        r.bold = True
    if text:
        p.add_run(text)
    if align is not None:
        p.alignment = align
    if first is not None:
        p.paragraph_format.first_line_indent = first
    if bold is not None:
        for run in p.runs:
            run.bold = bold
    if size is not None:
        for run in p.runs:
            run.font.size = Pt(size)
    if space_before is not None:
        p.paragraph_format.space_before = Pt(space_before)
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p


def h(text):
    return doc.add_paragraph(text, style="SectionHeading")


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=60, start=100, bottom=60, end=100):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn("w:" + tag))
        if node is None:
            node = OxmlElement("w:" + tag)
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def no_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    cant.set(qn("w:val"), "true")
    tr_pr.append(cant)


def add_code(text, style_name="CodeBlock"):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    no_split(table.rows[0])
    cell = table.cell(0, 0)
    cell.width = BODY_WIDTH
    shade(cell, "F4F4F4")
    set_cell_margins(cell, 60, 100, 60, 100)
    cell.paragraphs[0]._p.getparent().remove(cell.paragraphs[0]._p)
    for line in text.strip("\n").split("\n"):
        p = cell.add_paragraph(line if line else " ", style=style_name)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_figure(filename, caption_text, width_cm=14.0):
    path = SCREENSHOTS / filename
    if not path.exists():
        print("Нет файла:", path)
        return False

    with Image.open(path) as image:
        pixel_width, pixel_height = image.size

    width = Cm(width_cm)
    height = width * pixel_height / pixel_width
    max_height = Cm(19)
    if height > max_height:
        width = width * max_height / height

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=width)

    cap = doc.add_paragraph(caption_text, style="CaptionText")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return True


def add_table(caption_text, headers, rows, widths=None):
    cap = doc.add_paragraph(caption_text, style="CaptionText")
    cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cap.paragraph_format.keep_with_next = True

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    if widths is None:
        widths = [BODY_WIDTH.cm / len(headers)] * len(headers)

    header = table.rows[0]
    no_split(header)
    tr_pr = header._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)

    for i, text in enumerate(headers):
        cell = header.cells[i]
        cell.width = Cm(widths[i])
        shade(cell, "D9E2F3")
        set_cell_margins(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.style = "TableText"
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True

    for row_index, row in enumerate(rows):
        table_row = table.add_row()
        no_split(table_row)
        for i, value in enumerate(row):
            cell = table_row.cells[i]
            cell.width = Cm(widths[i])
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.style = "TableText"
            if row_index < len(rows) - 1:
                p.paragraph_format.keep_with_next = True
            p.add_run(str(value))

    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def title_line(text, bold=False, size=14):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    return p


def empty_lines(count):
    for _ in range(count):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)


# ---------------------------------------------------------------------------
# Титульный лист
# ---------------------------------------------------------------------------
title_line("АКАДЕМИЯ УПРАВЛЕНИЯ ПРИ ПРЕЗИДЕНТЕ РЕСПУБЛИКИ БЕЛАРУСЬ", size=12.5)
title_line("Институт управленческих кадров")
title_line("Кафедра управления информационными ресурсами")
title_line("Учебная дисциплина «Web-технологии»")
empty_lines(7)
title_line("ОТЧЁТ", bold=True)
title_line("по лабораторной работе № 10", bold=True)
title_line("«Разработка REST API на Express", bold=True)
title_line("с подключением PostgreSQL»", bold=True)
empty_lines(6)

for label, value in (("Студент УИР-1", "Д. А. Осташевская"),
                     ("Преподаватель", "И. А. Юрча")):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.tab_stops.add_tab_stop(BODY_WIDTH, WD_TAB_ALIGNMENT.RIGHT)
    p.add_run(label + "\t" + value)

empty_lines(5)
title_line("Минск 2026")

# ---------------------------------------------------------------------------
# Введение
# ---------------------------------------------------------------------------
doc.add_page_break()

intro = para(
    lead="Цель работы: ",
    text="освоить разработку серверного приложения на Node.js с использованием "
         "Express и PostgreSQL: создать Express-приложение, настроить "
         "маршрутизацию и middleware, подключить существующую базу данных "
         "через пул соединений pg, реализовать CRUD REST API с параметризованными "
         "SQL-запросами, поиском, валидацией и обработкой ошибок, а также "
         "подготовить публикацию приложения на GitHub и Render."
)

para(lead="Предметная область: ",
     text="«Складской учёт». Основная сущность — Product (товар). Предметная "
          "область и база данных перенесены из лабораторных работ WT-7 и WT-8 "
          "без создания новой базы: используется существующая таблица Products "
          "в базе данных wt_lab8.")

para(lead="Исходные данные: ",
     text="проект WT-8 (ASP.NET Core Razor Pages + PostgreSQL) и его база данных. "
          "В WT-10 серверная часть реализована заново на Node.js и Express, "
          "а доступ к данным организован не через Entity Framework Core, "
          "а через драйвер pg и SQL-запросы.")

add_table(
    "Таблица 1 – Используемые версии программного обеспечения",
    ["Компонент", "Версия"],
    [
        ["Node.js", "22.23.5"],
        ["npm", "10.9.9"],
        ["Express", "4.22.3"],
        ["pg (node-postgres)", "8.23.1"],
        ["dotenv", "16.6.1"],
        ["PostgreSQL", "16.16"],
        ["СУБД для локальной проверки", "PostgreSQL 16 (Docker)"],
    ],
    widths=[8.0, 8.5],
)

para("Проверка выполнялась в контейнерах Node.js 22 и PostgreSQL 16. "
     "Приложение также подготовлено к запуску на Render: порт читается из "
     "переменной PORT, сервер слушает 0.0.0.0, строка подключения задаётся "
     "переменной DATABASE_URL.")

# ---------------------------------------------------------------------------
# 1. Создание проекта
# ---------------------------------------------------------------------------
h("1. Создание Express-проекта")

para("Проект создан в папке wt-lab10-10express-ostashevskaya. Выполнены "
     "инициализация npm-проекта и установка Express, драйвера PostgreSQL "
     "и пакета dotenv для чтения локального файла .env:")
add_code("""mkdir wt-lab10-10express-ostashevskaya
cd wt-lab10-10express-ostashevskaya
npm init -y
npm install express pg dotenv""")

para("В package.json добавлена команда запуска, а также указаны зависимости "
     "и минимальная версия Node.js. Файл package-lock.json фиксирует точные "
     "версии всех пакетов.")
add_code("""{
  "name": "wt-lab10-10express-ostashevskaya",
  "version": "1.0.0",
  "main": "app.js",
  "scripts": {
    "start": "node app.js",
    "dev": "node --watch app.js"
  },
  "engines": {
    "node": ">=18"
  },
  "dependencies": {
    "dotenv": "^16.4.7",
    "express": "^4.21.2",
    "pg": "^8.13.1"
  }
}""")

para("Структура проекта:")
add_code("""wt-lab10-10express-ostashevskaya/
├── db/
│   ├── index.js          пул соединений PostgreSQL
│   ├── schema.sql        подготовка таблицы Products
│   └── seed.sql          начальные данные для чистой базы
├── docs/
│   ├── api-test.sh       проверка API
│   ├── db-check.sql      проверка данных в PostgreSQL
│   └── otchet/           отчёт
├── app.js                Express-приложение
├── package.json
├── package-lock.json
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
└── render.yaml""")

para("Минимальный Express-сервер создаёт приложение, регистрирует маршрут "
     "GET / и начинает прослушивание порта. Порт берётся из переменной "
     "окружения PORT, а если она не задана — используется 3000. Привязка "
     "к 0.0.0.0 необходима для работы в контейнере и на Render.")
add_code("""const express = require("express");
const app = express();
const port = Number(process.env.PORT) || 3000;

app.get("/", (req, res) => {
  res.type("text/plain; charset=utf-8").send("Express работает!");
});

app.listen(port, "0.0.0.0", () => {
  console.log(`Server started on port ${port}`);
});""")

para("После запуска команды npm start приложение доступно по адресу "
     "http://localhost:3000. Корневой маршрут возвращает строку "
     "«Express работает!» с кодом 200.")

# ---------------------------------------------------------------------------
# 2. Маршрутизация и middleware
# ---------------------------------------------------------------------------
h("2. Маршрутизация и middleware")

para("Для разбора JSON-тела запроса подключён встроенный middleware "
     "express.json(). Он размещён до маршрутов, которые используют req.body. "
     "Дополнительно добавлено собственное middleware журналирования: после "
     "завершения ответа в консоль выводится метод, URL, код ответа и время "
     "выполнения запроса.")
add_code("""app.use(express.json());

app.use((req, res, next) => {
  const startedAt = Date.now();

  res.on("finish", () => {
    const duration = Date.now() - startedAt;
    console.log(
      `${req.method} ${req.originalUrl} -> ${res.statusCode} (${duration} ms)`
    );
  });

  next();
});""")

para("Информационный маршрут GET /api/info возвращает сведения о приложении "
     "и список доступных методов API. Тестовый маршрут POST /api/test "
     "показывает, что JSON-тело корректно разобрано и доступно в req.body.")
add_code("""app.get("/api/info", (req, res) => {
  res.json({
    application: "Web Technologies",
    technology: "Node.js + Express",
    database: "PostgreSQL",
    lab: "WT-10",
    version: "1.0.0",
    endpoints: [ /* ... */ ]
  });
});

app.post("/api/test", (req, res) => {
  res.json({
    message: "Данные получены",
    data: req.body
  });
});""")

para("Результат запроса GET /api/info показан на рисунке 1.")
add_figure("api-info-crop.jpeg", "Рисунок 1 – Ответ GET /api/info", width_cm=14.5)

para("Проверка тестового POST-маршрута:")
add_code("""POST /api/test
Content-Type: application/json

{"name": "Ноутбук", "price": 2500}

Ответ:
{"message":"Данные получены","data":{"name":"Ноутбук","price":2500}}""")

para("Все маршруты приложения перечислены в таблице 2.")
add_table(
    "Таблица 2 – Маршруты REST API",
    ["Метод", "URL", "Назначение", "Код успеха"],
    [
        ["GET", "/", "проверка работы сервера", "200"],
        ["GET", "/api/info", "информация о приложении", "200"],
        ["GET", "/api/db-test", "проверка подключения к PostgreSQL", "200"],
        ["GET", "/api/products", "список товаров", "200"],
        ["GET", "/api/products/:id", "товар по идентификатору", "200"],
        ["GET", "/api/products/search?name=...", "поиск по наименованию", "200"],
        ["POST", "/api/products", "создание товара", "201"],
        ["PUT", "/api/products/:id", "изменение товара", "200"],
        ["DELETE", "/api/products/:id", "удаление товара", "200"],
        ["POST", "/api/test", "эхо JSON-тела", "200"],
    ],
    widths=[2.2, 7.3, 5.5, 1.5],
)

# ---------------------------------------------------------------------------
# 3. Подключение PostgreSQL
# ---------------------------------------------------------------------------
h("3. Подключение PostgreSQL")

para("Для подключения Node.js к PostgreSQL используется пакет pg. Вместо "
     "отдельного соединения применяется пул Pool: он переиспользует уже "
     "открытые соединения, ограничивает их максимальное количество и корректно "
     "обрабатывает ошибки простаивающих соединений. Модуль db/index.js "
     "показан ниже.")
add_code("""require("dotenv").config();

const { Pool, types } = require("pg");

// numeric (OID 1700) возвращаем в JSON числом, а не строкой.
types.setTypeParser(1700, (value) => Number(value));

const connectionString =
  process.env.DATABASE_URL ||
  "postgresql://postgres:postgres@localhost:5432/wt_lab8";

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

pool.on("error", (error) => {
  console.error("Unexpected PostgreSQL pool error:", error.message);
});

module.exports = pool;""")

para("Строка подключения не хранится в исходном коде: локально она задаётся "
     "в файле .env (он добавлен в .gitignore), а на Render — в переменной "
     "окружения DATABASE_URL. Для внешней строки подключения Render, "
     "требующей SSL, предусмотрен флаг DATABASE_SSL=true. Параметры "
     "приведены в таблице 3.")
add_table(
    "Таблица 3 – Переменные окружения",
    ["Переменная", "Назначение", "По умолчанию"],
    [
        ["DATABASE_URL", "строка подключения к PostgreSQL", "локальная wt_lab8"],
        ["DATABASE_SSL", "включение SSL для внешней БД", "не задана"],
        ["PORT", "порт HTTP-сервера", "3000"],
        ["PGPOOL_MAX", "максимум соединений в пуле", "10"],
    ],
    widths=[4.0, 8.0, 4.5],
)

para("Маршрут GET /api/db-test выполняет SQL-запрос и возвращает текущее время "
     "сервера, имя базы данных, пользователя и версию PostgreSQL. Это "
     "подтверждает, что Express действительно подключён к базе, а не работает "
     "с данными в памяти.")
add_code("""app.get("/api/db-test", async (req, res) => {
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
    console.error(error);
    res.status(500).json({
      error: "Ошибка подключения к базе данных"
    });
  }
});""")

para("Результат проверки подключения показан на рисунке 2.")
add_figure("api-db-test-crop.jpeg",
           "Рисунок 2 – Ответ GET /api/db-test", width_cm=14.5)

# ---------------------------------------------------------------------------
# 4. Подготовка существующей базы
# ---------------------------------------------------------------------------
h("4. Подготовка существующей базы данных")

para("В WT-10 не создаётся новая база: используется PostgreSQL из WT-7/WT-8. "
     "Таблица Products в WT-8 содержит поля Id, Name, Sku, Category, Supplier, "
     "Quantity, Price, IsAvailable, ReceivedAt и Description. В схеме WT-10 "
     "используются поля Id, Name, Category, Price, IsAvailable, CreatedAt "
     "и Description. Поэтому перед запуском API выполняется идемпотентный "
     "скрипт db/schema.sql, который:")

for item in [
    "добавляет недостающие поля Description и CreatedAt;",
    "заполняет CreatedAt для существующих строк (из ReceivedAt, если поле есть);",
    "задаёт значения по умолчанию для старых обязательных полей Sku, Supplier, "
    "Quantity, ReceivedAt и Warehouse, чтобы INSERT из WT-10 мог их не указывать;",
    "создаёт индекс IX_Products_Name для поиска по наименованию.",
]:
    para(item, style="Normal", first=Cm(1.25))

para("Скрипт не удаляет данные и не пересоздаёт таблицу, поэтому все товары, "
     "созданные в предыдущих работах, сохраняются.")
add_code("""ALTER TABLE "Products"
    ADD COLUMN IF NOT EXISTS "Description" text;

ALTER TABLE "Products"
    ADD COLUMN IF NOT EXISTS "CreatedAt" timestamp without time zone;

UPDATE "Products"
SET "CreatedAt" = COALESCE("ReceivedAt", now())
WHERE "CreatedAt" IS NULL;

ALTER TABLE "Products"
    ALTER COLUMN "CreatedAt" SET DEFAULT now();

ALTER TABLE "Products"
    ALTER COLUMN "CreatedAt" SET NOT NULL;

-- Совместимость со старыми обязательными полями
ALTER TABLE "Products"
    ALTER COLUMN "Supplier" SET DEFAULT 'Не указан';
ALTER TABLE "Products"
    ALTER COLUMN "Quantity" SET DEFAULT 0;""")

para("Применение скрипта и проверка структуры таблицы:")
add_code("""psql "$DATABASE_URL" -f db/schema.sql
psql "$DATABASE_URL" -f db/seed.sql   # только для пустой базы

\\d "Products\"""")

para("Структура таблицы Products и находящиеся в ней товары показаны на "
     "рисунке 3. В таблице есть все поля, необходимые API, а также сохранены "
     "поля предыдущих лабораторных работ. Значения Sku, Supplier, Quantity "
     "и ReceivedAt для новых записей заполняются значениями по умолчанию.")
add_figure("postgres-products.jpeg",
           "Рисунок 3 – Структура и данные таблицы Products в PostgreSQL",
           width_cm=16.5)

# ---------------------------------------------------------------------------
# 5. CRUD API
# ---------------------------------------------------------------------------
h("5. Реализация CRUD API")

para("Для выборки товаров используется единый список полей PRODUCT_COLUMNS. "
     "Список товаров сортируется по Id. Все значения, приходящие от клиента, "
     "передаются в SQL отдельно от текста запроса — через параметры $1, $2 "
     "и т. д. Конкатенация пользовательских данных со строкой SQL не "
     "применяется.")
add_code("""const PRODUCT_COLUMNS = `
    "Id",
    "Name",
    "Category",
    "Price",
    "IsAvailable",
    "CreatedAt",
    "Description"
`;

app.get("/api/products", async (req, res) => {
  try {
    const result = await pool.query(`
      SELECT ${PRODUCT_COLUMNS}
      FROM "Products"
      ORDER BY "Id"
    `);

    res.json(result.rows);
  } catch (error) {
    console.error(error);
    res.status(500).json({
      error: "Ошибка получения товаров"
    });
  }
});""")

para("Получение товара по идентификатору дополнительно проверяет, что Id — "
     "целое положительное число. Если товара нет, возвращается 404; если "
     "идентификатор некорректен — 400.")
add_code("""app.get("/api/products/:id", async (req, res) => {
  const id = parseId(req.params.id);

  if (id === null) {
    return res.status(400).json({
      error: "Некорректный идентификатор товара"
    });
  }

  try {
    const result = await pool.query(
      `SELECT ${PRODUCT_COLUMNS}
       FROM "Products"
       WHERE "Id" = $1`,
      [id]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({ error: "Товар не найден" });
    }

    res.json(result.rows[0]);
  } catch (error) {
    console.error(error);
    res.status(500).json({ error: "Ошибка получения товара" });
  }
});""")

para("При создании товара используются поля Name, Category, Price, "
     "IsAvailable, CreatedAt и Description. Дата создания заполняется "
     "функцией NOW(), а идентификатор генерируется базой данных. Оператор "
     "RETURNING позволяет сразу вернуть созданную запись с кодом 201.")
add_code("""app.post("/api/products", async (req, res) => {
  const { value, errors } = validateProduct(req.body);

  if (errors.length > 0) {
    return res.status(400).json({
      error: "Некорректные данные товара",
      details: errors
    });
  }

  try {
    const result = await pool.query(
      `INSERT INTO "Products"
       ("Name", "Category", "Price", "IsAvailable", "CreatedAt", "Description")
       VALUES ($1, $2, $3, $4, NOW(), $5)
       RETURNING ${PRODUCT_COLUMNS}`,
      [
        value.name,
        value.category,
        value.price,
        value.isAvailable,
        value.description
      ]
    );

    res.status(201).json(result.rows[0]);
  } catch (error) {
    console.error(error);
    res.status(500).json({ error: "Ошибка создания товара" });
  }
});""")

para("Изменение товара реализовано методом PUT: обновляются все поля "
     "предметной области, а если запись с указанным Id отсутствует, "
     "возвращается 404. Удаление также использует RETURNING, чтобы вернуть "
     "удалённый товар в ответе.")
add_code("""app.put("/api/products/:id", async (req, res) => {
  /* проверка Id и тела запроса */

  const result = await pool.query(
    `UPDATE "Products"
     SET
       "Name" = $1,
       "Category" = $2,
       "Price" = $3,
       "IsAvailable" = $4,
       "Description" = $5
     WHERE "Id" = $6
     RETURNING ${PRODUCT_COLUMNS}`,
    [name, category, price, isAvailable, description, id]
  );

  if (result.rows.length === 0) {
    return res.status(404).json({ error: "Товар не найден" });
  }

  res.json(result.rows[0]);
});

app.delete("/api/products/:id", async (req, res) => {
  const result = await pool.query(
    `DELETE FROM "Products"
     WHERE "Id" = $1
     RETURNING ${PRODUCT_COLUMNS}`,
    [id]
  );

  if (result.rows.length === 0) {
    return res.status(404).json({ error: "Товар не найден" });
  }

  res.json({
    message: "Товар удалён",
    product: result.rows[0]
  });
});""")

para("Список товаров, полученный через API, показан на рисунке 4. Цена "
     "возвращается числом, дата — в формате ISO 8601.")
add_figure("api-products-crop.jpeg",
           "Рисунок 4 – Ответ GET /api/products", width_cm=11.5)

para("Создание товара через POST /api/products:")
add_code("""POST /api/products
Content-Type: application/json

{
  "name": "Клавиатура",
  "category": "Аксессуары",
  "price": 150,
  "isAvailable": true,
  "description": "Механическая клавиатура"
}

HTTP 201 Created
{
  "Id": 8,
  "Name": "Клавиатура",
  "Category": "Аксессуары",
  "Price": 150,
  "IsAvailable": true,
  "CreatedAt": "2026-12-05T21:51:36.749Z",
  "Description": "Механическая клавиатура"
}""")

para("Изменение созданного товара:")
add_code("""PUT /api/products/8
Content-Type: application/json

{
  "name": "Клавиатура Pro",
  "category": "Аксессуары",
  "price": 220,
  "isAvailable": true,
  "description": "Обновлённое описание"
}

HTTP 200 OK
{
  "Id": 8,
  "Name": "Клавиатура Pro",
  "Category": "Аксессуары",
  "Price": 220,
  "IsAvailable": true,
  "CreatedAt": "2026-12-05T21:51:36.749Z",
  "Description": "Обновлённое описание"
}""")

para("Удаление товара и повторная попытка его получить:")
add_code("""DELETE /api/products/8

HTTP 200 OK
{
  "message": "Товар удалён",
  "product": {
    "Id": 8,
    "Name": "Клавиатура Pro",
    "Price": 220,
    "...": "..."
  }
}

GET /api/products/8
HTTP 404 Not Found
{"error":"Товар не найден"}""")

para("Все CRUD-операции возвращают корректные HTTP-коды: 200 при успешном "
     "получении, изменении и удалении, 201 при создании, 400 при некорректных "
     "данных, 404 при отсутствии товара. Полный протокол проверки приведён "
     "в приложении А.")

# ---------------------------------------------------------------------------
# 6. Поиск, валидация и ошибки
# ---------------------------------------------------------------------------
h("6. Поиск, валидация и обработка ошибок")

para("Поиск выполняется по наименованию без учёта регистра. Используется "
     "оператор ILIKE и параметризованный шаблон %значение%. Маршрут "
     "/api/products/search объявлен до маршрута /api/products/:id, иначе "
     "Express воспринял бы слово search как идентификатор товара.")
add_code("""app.get("/api/products/search", async (req, res) => {
  try {
    const name = typeof req.query.name === "string"
      ? req.query.name.trim()
      : "";

    const result = await pool.query(
      `SELECT ${PRODUCT_COLUMNS}
       FROM "Products"
       WHERE "Name" ILIKE $1
       ORDER BY "Id"`,
      [`%${name}%`]
    );

    res.json(result.rows);
  } catch (error) {
    console.error(error);
    res.status(500).json({ error: "Ошибка поиска" });
  }
});""")

para("Результат поиска по строке «ноутбук» показан на рисунке 5.")
add_figure("api-search-crop.jpeg",
           "Рисунок 5 – Результат GET /api/products/search?name=ноутбук",
           width_cm=14.5)

para("Перед созданием и изменением товара выполняется валидация входных "
     "данных. Проверяются обязательные поля, типы значений, длины строк "
     "и диапазон цены. Правила приведены в таблице 4.")
add_table(
    "Таблица 4 – Правила валидации товара",
    ["Поле", "Правило"],
    [
        ["name", "непустая строка не длиннее 100 символов"],
        ["category", "непустая строка не длиннее 50 символов"],
        ["price", "число больше 0 и не больше 1 000 000"],
        ["isAvailable", "логическое значение true или false"],
        ["description", "необязательная строка не длиннее 300 символов"],
    ],
    widths=[4.0, 12.5],
)

para("Если данные некорректны, возвращается 400 с перечнем ошибок:")
add_code("""POST /api/products
{"price": 150}

HTTP 400 Bad Request
{
  "error": "Некорректные данные товара",
  "details": [
    "name — обязательное поле",
    "category — обязательное поле",
    "isAvailable — обязательное логическое значение (true/false)"
  ]
}""")

para("В конце приложения зарегистрирован обработчик неизвестного маршрута, "
     "который возвращает 404 в формате JSON. Отдельный обработчик ошибок "
     "перехватывает некорректный JSON (400) и слишком большое тело запроса "
     "(413), а все остальные ошибки логирует и возвращает 500.")
add_code("""app.use((req, res) => {
  res.status(404).json({ error: "Маршрут не найден" });
});

app.use((error, req, res, next) => {
  if (error.type === "entity.parse.failed") {
    return res.status(400).json({
      error: "Некорректный JSON в теле запроса"
    });
  }

  if (error.type === "entity.too.large") {
    return res.status(413).json({
      error: "Слишком большое тело запроса"
    });
  }

  console.error(error);
  res.status(500).json({ error: "Внутренняя ошибка сервера" });
});""")

para("Проверка неизвестного маршрута GET /test показана на рисунке 6.")
add_figure("api-404-crop.jpeg",
           "Рисунок 6 – Ответ GET /test (404)", width_cm=12.5)

para("Некорректный JSON также обрабатывается без аварийного завершения "
     "приложения:")
add_code("""POST /api/products
{"name": "Товар", "price": }

HTTP 400 Bad Request
{"error":"Некорректный JSON в теле запроса"}""")

# ---------------------------------------------------------------------------
# 7. Проверка данных в PostgreSQL
# ---------------------------------------------------------------------------
h("7. Проверка данных в PostgreSQL")

para("Чтобы убедиться, что API действительно записывает данные в PostgreSQL, "
     "выполнена отдельная проверка цепочки HTTP → Express → SQL → PostgreSQL. "
     "Товар создан через POST, затем найден прямым SQL-запросом, изменён "
     "через PUT, снова проверен в базе и удалён через DELETE.")
add_code("""1. До создания: 6 товаров.

2. POST /api/products
{"Id":9,"Name":"Тестовый товар для проверки БД", ...,
 "Price":199.99,"IsAvailable":true}

3. SELECT * FROM "Products" WHERE "Id" = 9;
Id | Name                            | Price  | IsAvailable
 9 | Тестовый товар для проверки БД  | 199.99 | t

4. PUT /api/products/9
{"Id":9,"Name":"Тестовый товар (изменён)", ...,
 "Price":249.5,"IsAvailable":false}

5. SELECT * FROM "Products" WHERE "Id" = 9;
Id | Name                     | Price  | IsAvailable
 9 | Тестовый товар (изменён) | 249.50 | f

6. DELETE /api/products/9
{"message":"Товар удалён", ...}

7. SELECT COUNT(*) FROM "Products" WHERE "Id" = 9;
found = 0""")

para("Таким образом, данные, созданные и изменённые через REST API, "
     "сохраняются в таблице Products, а после удаления через API запись "
     "исчезает из базы. Полный вывод команд сохранён в файле "
     "docs/db-crud-demo-local.txt.")

para("Для проверки структуры и содержимого таблицы используется скрипт "
     "docs/db-check.sql:")
add_code("""SELECT
    "Id",
    "Name",
    "Category",
    "Price",
    "IsAvailable",
    "CreatedAt",
    "Description"
FROM "Products"
ORDER BY "Id";""")

# ---------------------------------------------------------------------------
# 8. GitHub и Render
# ---------------------------------------------------------------------------
h("8. Публикация на GitHub и Render")

para("Проект инициализирован как Git-репозиторий и отправлен на GitHub. "
     "Файл .env, содержащий строку подключения и пароль, в репозиторий "
     "не попадает.")
add_code("""git init
git add .
git commit -m "Create Express PostgreSQL API"
git branch -M main
git remote add origin https://github.com/odarya06/wt-lab10-10express-ostashevskaya.git
git push -u origin main""")

para("Ссылка на репозиторий: " + GITHUB_URL)

para("Для Render подготовлен файл render.yaml. Web Service использует runtime "
     "node, команды npm install и npm start. Строка подключения DATABASE_URL "
     "задаётся в настройках Render (sync: false) и не хранится в Git. Для "
     "внешней строки подключения предусмотрена переменная DATABASE_SSL=true.")
add_code("""services:
  - type: web
    name: wt-lab10-10express-ostashevskaya
    runtime: node
    plan: free
    branch: main
    buildCommand: npm install
    startCommand: npm start
    envVars:
      - key: DATABASE_URL
        sync: false
      # Для внешней строки подключения Render:
      # - key: DATABASE_SSL
      #   value: "true\"""")

para("Развёртывание через Blueprint можно запустить по ссылке "
     "https://render.com/deploy?repo="
     "https://github.com/odarya06/wt-lab10-10express-ostashevskaya. "
     "Render запросит значение DATABASE_URL при создании сервиса.")

para("Порядок публикации:")
for item in [
    "создать в Render новый Web Service и выбрать репозиторий проекта;",
    "указать Build Command — npm install, Start Command — npm start;",
    "добавить переменную DATABASE_URL со строкой подключения к PostgreSQL "
    "из WT-7/WT-8;",
    "при использовании внешней строки подключения добавить DATABASE_SSL=true;",
    "запустить Deploy и проверить /api/info и /api/products по публичному URL.",
]:
    para(item, style="Normal", first=Cm(1.25))

para("Публичный URL Render формируется после выполнения Deploy в аккаунте "
     "Render и имеет вид https://имя-приложения.onrender.com. На момент "
     "оформления отчёта Web Service подготовлен, но для получения URL "
     "требуется вход в аккаунт Render и запуск развёртывания.")

# ---------------------------------------------------------------------------
# 9. Заключение
# ---------------------------------------------------------------------------
h("9. Заключение")

para("В ходе лабораторной работы разработано серверное приложение на Node.js "
     "и Express, которое предоставляет REST API для работы с товарами и "
     "использует существующую базу данных PostgreSQL из WT-7/WT-8. "
     "Настроены маршрутизация и middleware, подключён пул соединений pg, "
     "реализованы полный CRUD, поиск, валидация и обработка ошибок. Все "
     "SQL-запросы к базе выполняются с параметрами, что исключает подстановку "
     "пользовательских данных в текст запроса.")

para("Проверка показала, что API возвращает корректные HTTP-коды и JSON, "
     "а созданные, изменённые и удалённые через API записи соответствующим "
     "образом отражаются в таблице Products. Проект подготовлен к публикации "
     "на GitHub и Render; строка подключения к базе данных хранится в "
     "переменных окружения и не попадает в репозиторий.")

# ---------------------------------------------------------------------------
# Приложение А
# ---------------------------------------------------------------------------
h("Приложение А. Протокол проверки API")

para("Ниже приведён фактический вывод скрипта docs/api-test.sh. Проверка "
     "выполнена для приложения, запущенного в контейнере Node.js 22 и "
     "подключённого к PostgreSQL 16.")
api_log = (BASE_DIR / "docs" / "api-test-local.txt").read_text(encoding="utf-8")
add_code(api_log, style_name="LogBlock")

# ---------------------------------------------------------------------------
# Сохранение
# ---------------------------------------------------------------------------
output = REPORT_DIR / "wt-lab10-ostashevskaya.docx"
doc.save(output)
print("Отчёт сохранён:", output)
