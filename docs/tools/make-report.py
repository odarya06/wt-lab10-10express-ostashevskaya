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
    for tag, value in (("top", top), ("start", start), ("bottom", bottom),
                       ("end", end)):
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


def add_figure(filename, caption_text, width_cm=16.0, max_height_cm=19.0):
    path = SCREENSHOTS / filename
    if not path.exists():
        print("Нет файла:", path)
        return False

    with Image.open(path) as image:
        pixel_width, pixel_height = image.size

    width = Cm(width_cm)
    height = width * pixel_height / pixel_width
    max_height = Cm(max_height_cm)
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


def bullets(items):
    for item in items:
        para(item, style="Normal", first=Cm(1.25))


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

doc.add_page_break()

# ---------------------------------------------------------------------------
# Введение
# ---------------------------------------------------------------------------
para(
    lead="Цель работы: ",
    text="освоить разработку серверного приложения на Node.js с использованием "
         "Express и PostgreSQL: создать Express-приложение, настроить "
         "маршрутизацию и middleware, подключить существующую базу данных "
         "через пул соединений pg, реализовать CRUD REST API с "
         "параметризованными SQL-запросами, поиском, валидацией и обработкой "
         "ошибок, а также подготовить публикацию приложения на GitHub и Render."
)

para(lead="Предметная область: ",
     text="«Складской учёт». Основная сущность — Product (товар). Предметная "
          "область и база данных перенесены из лабораторных работ WT-7 и WT-8 "
          "без создания новой базы: используется существующая таблица Products "
          "в базе данных wt_lab8.")

para(lead="Исходные данные: ",
     text="проект WT-8 (ASP.NET Core Razor Pages + PostgreSQL) и его база "
          "данных. В WT-10 серверная часть реализована заново на Node.js и "
          "Express, а доступ к данным организован не через Entity Framework "
          "Core, а через драйвер pg и SQL-запросы.")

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
# 1. Структура проекта
# ---------------------------------------------------------------------------
h("1. Структура проекта")

para("Проект создан в папке wt-lab10-10express-ostashevskaya. Выполнены "
     "инициализация npm-проекта и установка Express, драйвера PostgreSQL "
     "и пакета dotenv для чтения локального файла .env. Структура проекта "
     "показана на рисунке 1.")
add_figure("term-03-structure.png", "Рисунок 1 – Структура проекта WT-10",
           width_cm=14.0)

para("Каталог db содержит модуль подключения к PostgreSQL и SQL-скрипты "
     "подготовки базы. Основной файл приложения — app.js. Каталог docs "
     "используется для протоколов проверки, скриншотов и отчёта. Файл "
     "package.json с зависимостями и командой запуска показан на рисунке 2.")
add_figure("code-01-package.png", "Рисунок 2 – Файл package.json",
           width_cm=13.5)

para("Используемые версии Node.js и npm проверены командами node --version и "
     "npm --version (рисунок 3). Установка зависимостей выполнена командой "
     "npm install (рисунок 4). Файл package-lock.json фиксирует точные "
     "версии всех пакетов.")
add_figure("term-01-versions.png",
           "Рисунок 3 – Версии Node.js и npm", width_cm=16.0)
add_figure("term-02-install.png",
           "Рисунок 4 – Установка зависимостей", width_cm=16.0)

# ---------------------------------------------------------------------------
# 2. Express-приложение
# ---------------------------------------------------------------------------
h("2. Создание Express-приложения, маршрутизация и middleware")

para("Приложение создаёт объект express(), читает порт из переменной "
     "окружения PORT и начинает прослушивание на адресе 0.0.0.0. Привязка к "
     "0.0.0.0 необходима для работы в контейнере и на Render. Для разбора "
     "JSON-тела запроса подключён встроенный middleware express.json(). "
     "Дополнительно добавлено собственное middleware журналирования: после "
     "завершения ответа в консоль выводится метод, URL, код ответа и время "
     "выполнения запроса. Код показан на рисунке 5.")
add_figure("code-02-app-middleware.png",
           "Рисунок 5 – Middleware приложения", width_cm=14.0)

para("Информационный маршрут GET /api/info возвращает сведения о приложении "
     "и список доступных методов API. Тестовый маршрут POST /api/test "
     "показывает, что JSON-тело корректно разобрано. Маршрут GET /api/db-test "
     "выполняет SQL-запрос к PostgreSQL и возвращает текущее время сервера, "
     "имя базы данных, пользователя и версию СУБД. Эти маршруты показаны на "
     "рисунке 6.")
add_figure("code-03-app-info.png",
           "Рисунок 6 – Информационные маршруты и проверка PostgreSQL",
           width_cm=13.5)

para("Ответ корневого маршрута GET / показан на рисунке 7, ответ GET /api/info "
     "— на рисунке 8.")
add_figure("term-08-root.png", "Рисунок 7 – Ответ GET /", width_cm=16.0)
add_figure("term-09-info.png", "Рисунок 8 – Ответ GET /api/info", width_cm=16.0)

para("Запуск сервера выполняется командой npm start (рисунок 9). В конце "
     "файла app.js зарегистрированы обработчики сигналов SIGINT и SIGTERM: "
     "при остановке приложения HTTP-сервер закрывается, а пул соединений "
     "PostgreSQL корректно освобождается (рисунок 10).")
add_figure("term-07-server.png", "Рисунок 9 – Запуск сервера", width_cm=16.0)
add_figure("code-12-app-start.png",
           "Рисунок 10 – Запуск сервера и корректное завершение",
           width_cm=13.5)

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
     "открытые соединения, ограничивает их максимальное количество и "
     "корректно обрабатывает ошибки простаивающих соединений. Модуль "
     "db/index.js показан на рисунке 11.")
add_figure("code-04-db-index.png", "Рисунок 11 – Модуль db/index.js",
           width_cm=14.0)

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

para("Результат проверки подключения GET /api/db-test показан на рисунке 12. "
     "Ответ содержит имя базы wt_lab8 и версию PostgreSQL 16.16, что "
     "подтверждает реальное подключение Express к базе данных.")
add_figure("term-10-db-test.png",
           "Рисунок 12 – Ответ GET /api/db-test", width_cm=16.0)

# ---------------------------------------------------------------------------
# 4. Подготовка существующей базы
# ---------------------------------------------------------------------------
h("4. Подготовка существующей базы данных")

para("В WT-10 не создаётся новая база: используется PostgreSQL из WT-7/WT-8. "
     "Таблица Products в WT-8 содержит поля Id, Name, Sku, Category, Supplier, "
     "Quantity, Price, IsAvailable, ReceivedAt и Description. В схеме WT-10 "
     "используются поля Id, Name, Category, Price, IsAvailable, CreatedAt "
     "и Description. Поэтому перед запуском API выполняется идемпотентный "
     "скрипт db/schema.sql (рисунок 13), который:")

bullets([
    "добавляет недостающие поля Description и CreatedAt;",
    "заполняет CreatedAt для существующих строк (из ReceivedAt, если поле есть);",
    "задаёт значения по умолчанию для старых обязательных полей Sku, Supplier, "
    "Quantity, ReceivedAt и Warehouse, чтобы INSERT из WT-10 мог их не указывать;",
    "создаёт индекс IX_Products_Name для поиска по наименованию.",
])

para("Скрипт не удаляет данные и не пересоздаёт таблицу, поэтому все товары, "
     "созданные в предыдущих работах, сохраняются.")
add_figure("code-05-schema-sql.png",
           "Рисунок 13 – Скрипт db/schema.sql", width_cm=13.5)

para("Применение скрипта показано на рисунке 14. Повторный запуск не приводит "
     "к ошибкам: существующие таблица и поля пропускаются.")
add_figure("term-04-schema.png",
           "Рисунок 14 – Применение db/schema.sql", width_cm=16.0)

para("Структура таблицы Products после подготовки показана на рисунке 15. "
     "В таблице есть все поля, необходимые API, а также сохранены поля "
     "предыдущих лабораторных работ. Значения Sku, Supplier, Quantity "
     "и ReceivedAt для новых записей заполняются значениями по умолчанию.")
add_figure("term-05-psql-columns.png",
           "Рисунок 15 – Структура таблицы Products", width_cm=16.0)

para("Содержимое таблицы Products и количество товаров по категориям "
     "показаны на рисунке 16. В базе находятся шесть товаров, перенесённых "
     "из WT-7/WT-8.")
add_figure("term-06-psql-products.png",
           "Рисунок 16 – Данные таблицы Products", width_cm=16.0)

# ---------------------------------------------------------------------------
# 5. CRUD API
# ---------------------------------------------------------------------------
h("5. Реализация CRUD API")

para("Для выборки товаров используется единый список полей PRODUCT_COLUMNS. "
     "Список товаров сортируется по Id. Все значения, приходящие от клиента, "
     "передаются в SQL отдельно от текста запроса — через параметры $1, $2 "
     "и т. д. Конкатенация пользовательских данных со строкой SQL не "
     "применяется. Получение списка и поиск показаны на рисунке 17.")
add_figure("code-06-app-list-search.png",
           "Рисунок 17 – Получение списка и поиск товаров", width_cm=13.5)

para("Ответ GET /api/products показан на рисунке 18. Цена возвращается "
     "числом, дата — в формате ISO 8601.")
add_figure("term-11-list.png", "Рисунок 18 – Ответ GET /api/products",
           width_cm=16.0)

para("Получение товара по идентификатору дополнительно проверяет, что Id — "
     "целое положительное число. Если товара нет, возвращается 404; если "
     "идентификатор некорректен — 400. При создании товара дата создания "
     "заполняется функцией NOW(), а идентификатор генерируется базой данных. "
     "Оператор RETURNING позволяет сразу вернуть созданную запись с кодом "
     "201. Код показан на рисунке 19.")
add_figure("code-07-app-get-create.png",
           "Рисунок 19 – Получение по Id и создание товара", width_cm=13.5)

para("Ответ GET /api/products/1 приведён на рисунке 20, создание товара "
     "через POST /api/products — на рисунке 21.")
add_figure("term-12-one.png", "Рисунок 20 – Ответ GET /api/products/1",
           width_cm=16.0)
add_figure("term-14-create.png", "Рисунок 21 – Создание товара (201)",
           width_cm=16.0)

para("Изменение товара реализовано методом PUT: обновляются все поля "
     "предметной области, а если запись с указанным Id отсутствует, "
     "возвращается 404. Удаление также использует RETURNING, чтобы вернуть "
     "удалённый товар в ответе. Код показан на рисунке 22.")
add_figure("code-08-app-update-delete.png",
           "Рисунок 22 – Изменение и удаление товара", width_cm=13.5)

para("Изменение созданного товара показано на рисунке 23, проверка записи "
     "после изменения — на рисунке 24. Удаление товара приведено на "
     "рисунке 25, повторная попытка получить удалённый товар — на рисунке 26.")
add_figure("term-15-update.png",
           "Рисунок 23 – Изменение товара (PUT)", width_cm=16.0)
add_figure("term-16-after-update.png",
           "Рисунок 24 – Товар после изменения", width_cm=16.0)
add_figure("term-17-delete.png", "Рисунок 25 – Удаление товара",
           width_cm=16.0)
add_figure("term-18-deleted.png",
           "Рисунок 26 – Ответ 404 после удаления", width_cm=16.0)

para("Все CRUD-операции возвращают корректные HTTP-коды: 200 при успешном "
     "получении, изменении и удалении, 201 при создании, 400 при некорректных "
     "данных, 404 при отсутствии товара.")

# ---------------------------------------------------------------------------
# 6. Поиск, валидация и ошибки
# ---------------------------------------------------------------------------
h("6. Поиск, валидация и обработка ошибок")

para("Поиск выполняется по наименованию без учёта регистра. Используется "
     "оператор ILIKE и параметризованный шаблон %значение%. Маршрут "
     "/api/products/search объявлен до маршрута /api/products/:id, иначе "
     "Express воспринял бы слово search как идентификатор товара. Результат "
     "поиска по строке «ноутбук» показан на рисунке 27.")
add_figure("term-13-search.png",
           "Рисунок 27 – Поиск GET /api/products/search?name=ноутбук",
           width_cm=16.0)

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

para("Если данные некорректны, возвращается 400 с перечнем ошибок "
     "(рисунок 28).")
add_figure("term-19-validation.png",
           "Рисунок 28 – Ошибка валидации (400)", width_cm=16.0)

para("В конце приложения зарегистрирован обработчик неизвестного маршрута, "
     "который возвращает 404 в формате JSON. Отдельный обработчик ошибок "
     "перехватывает некорректный JSON (400) и слишком большое тело запроса "
     "(413), а все остальные ошибки логирует и возвращает 500. Код "
     "обработчиков показан на рисунке 29.")
add_figure("code-09-app-errors.png",
           "Рисунок 29 – Обработка ошибок", width_cm=14.0)

para("Проверка неизвестного маршрута GET /test показана на рисунке 30. "
     "Некорректный JSON также обрабатывается без аварийного завершения "
     "приложения (рисунок 31).")
add_figure("term-20-404.png", "Рисунок 30 – Ответ GET /test (404)",
           width_cm=16.0)
add_figure("term-21-bad-json.png",
           "Рисунок 31 – Некорректный JSON (400)", width_cm=16.0)

# ---------------------------------------------------------------------------
# 7. Проверка данных в PostgreSQL
# ---------------------------------------------------------------------------
h("7. Проверка данных в PostgreSQL")

para("Чтобы убедиться, что API действительно записывает данные в PostgreSQL, "
     "выполнена отдельная проверка цепочки HTTP → Express → SQL → PostgreSQL. "
     "Товар создан через POST, затем найден прямым SQL-запросом, изменён "
     "через PUT, снова проверен в базе и удалён через DELETE. Протокол "
     "проверки показан на рисунке 32.")
add_figure("term-25-db-chain.png",
           "Рисунок 32 – Проверка цепочки HTTP → SQL → PostgreSQL",
           width_cm=14.5)

para("Данные, созданные и изменённые через REST API, сохраняются в таблице "
     "Products, а после удаления через API запись исчезает из базы. Полный "
     "вывод команд сохранён в файле docs/db-crud-demo-local.txt.")

# ---------------------------------------------------------------------------
# 8. Docker
# ---------------------------------------------------------------------------
h("8. Запуск в Docker")

para("Для локальной проверки подготовлен Dockerfile на основе образа "
     "node:22-alpine (рисунок 33). Каталог node_modules исключён через "
     ".dockerignore, зависимости устанавливаются командой npm ci. "
     "Файл docker-compose.yml описывает два сервиса — приложение и "
     "PostgreSQL (рисунок 34).")
add_figure("code-13-docker.png", "Рисунок 33 – Dockerfile",
           width_cm=13.5)
add_figure("code-14-docker-compose.png",
           "Рисунок 34 – docker-compose.yml", width_cm=13.5)

para("Образ собран командой docker build (рисунок 35). Контейнеры "
     "приложения и базы данных запущены в общей сети wt10-net; приложение "
     "подключилось к PostgreSQL по имени сервиса. Список запущенных "
     "контейнеров показан на рисунке 36.")
add_figure("term-22-docker-build.png",
           "Рисунок 35 – Сборка Docker-образа", width_cm=16.0)
add_figure("term-23-docker-ps.png",
           "Рисунок 36 – Запущенные контейнеры", width_cm=16.0)

# ---------------------------------------------------------------------------
# 9. GitHub и Render
# ---------------------------------------------------------------------------
h("9. Публикация на GitHub и Render")

para("Проект инициализирован как Git-репозиторий и отправлен на GitHub. "
     "Файл .env, содержащий строку подключения и пароль, в репозиторий "
     "не попадает — он перечислен в .gitignore (рисунок 37).")
add_figure("code-10-gitignore.png", "Рисунок 37 – Файл .gitignore",
           width_cm=13.5)

para("Удалённый репозиторий и история коммитов показаны на рисунке 38.")
add_figure("term-24-git.png", "Рисунок 38 – Git-репозиторий",
           width_cm=16.0)

para("Ссылка на репозиторий: " + GITHUB_URL)

para("Для Render подготовлен файл render.yaml (рисунок 39). Web Service "
     "использует runtime node, команды npm install и npm start. Строка "
     "подключения DATABASE_URL задаётся в настройках Render (sync: false) "
     "и не хранится в Git. Для внешней строки подключения предусмотрена "
     "переменная DATABASE_SSL=true.")
add_figure("code-11-render.png", "Рисунок 39 – Файл render.yaml",
           width_cm=13.5)

para("Развёртывание через Blueprint можно запустить по ссылке "
     "https://render.com/deploy?repo="
     "https://github.com/odarya06/wt-lab10-10express-ostashevskaya. "
     "Render запросит значение DATABASE_URL при создании сервиса.")

para("Порядок публикации:")
bullets([
    "создать в Render новый Web Service и выбрать репозиторий проекта;",
    "указать Build Command — npm install, Start Command — npm start;",
    "добавить переменную DATABASE_URL со строкой подключения к PostgreSQL "
    "из WT-7/WT-8;",
    "при использовании внешней строки подключения добавить DATABASE_SSL=true;",
    "запустить Deploy и проверить /api/info и /api/products по публичному URL.",
])

para("Публичный URL Render формируется после выполнения Deploy в аккаунте "
     "Render и имеет вид https://имя-приложения.onrender.com. На момент "
     "оформления отчёта Web Service подготовлен, но для получения URL "
     "требуется вход в аккаунт Render и запуск развёртывания.")

# ---------------------------------------------------------------------------
# 10. Результаты проверки
# ---------------------------------------------------------------------------
h("10. Результаты проверки")

para("Проверка выполнялась по локально запущенному приложению и базе wt_lab8. "
     "Все операции CRUD, поиск, валидация и обработка ошибок отработали без "
     "сбоев. Результаты сведены в таблицу 5.")
add_table(
    "Таблица 5 – Результаты проверки приложения",
    ["Проверка", "Ожидаемый результат", "Получено"],
    [
        ["GET /", "200, текст «Express работает!»", "200"],
        ["GET /api/info", "200, JSON с описанием API", "200"],
        ["GET /api/db-test", "200, данные PostgreSQL", "200"],
        ["GET /api/products", "200, список из 6 товаров", "200"],
        ["GET /api/products/1", "200, товар с Id=1", "200"],
        ["Поиск name=ноутбук", "200, один товар", "200"],
        ["POST /api/products", "201, созданный товар", "201"],
        ["PUT /api/products/7", "200, изменённый товар", "200"],
        ["GET после изменения", "200, новые значения", "200"],
        ["DELETE /api/products/7", "200, удалённый товар", "200"],
        ["GET удалённого товара", "404, «Товар не найден»", "404"],
        ["POST с неполными данными", "400, список ошибок", "400"],
        ["GET /test", "404, «Маршрут не найден»", "404"],
        ["POST с некорректным JSON", "400, ошибка разбора", "400"],
        ["Проверка записи в PostgreSQL", "запись создаётся и удаляется", "выполнено"],
    ],
    widths=[5.7, 7.3, 3.5],
)

para("После перезапуска приложения данные сохраняются, поскольку они "
     "находятся в PostgreSQL, а не в памяти процесса. Все SQL-запросы "
     "выполняются с параметрами, поэтому пользовательские данные не "
     "подставляются в текст запроса.")

# ---------------------------------------------------------------------------
# Вывод
# ---------------------------------------------------------------------------
h("Вывод")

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
