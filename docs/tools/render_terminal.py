#!/usr/bin/env python3
"""Рендер фактического вывода команд WT-10 в изображения терминала."""
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cdp_shot import Chrome

BASE = Path(__file__).resolve().parents[2]
TERM = BASE / "docs" / "terminal"
OUT = BASE / "docs" / "screenshots"
TMP = BASE / "docs" / "tmp"
TMP.mkdir(parents=True, exist_ok=True)

TEMPLATE = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<style>
  body {{ margin:0; background:#1e1e1e; }}
  .window {{ background:#1e1e1e; }}
  .titlebar {{ height:38px; background:#323233; display:flex; align-items:center;
               padding:0 14px; gap:8px; color:#cccccc; font-size:13px; }}
  .dot {{ width:12px; height:12px; border-radius:50%; }}
  .red {{ background:#ff5f57; }} .yellow {{ background:#febc2e; }}
  .green {{ background:#28c840; }}
  .title {{ margin-left:12px; opacity:.85; }}
  pre {{ margin:0; padding:18px 22px 26px 22px; color:#d4d4d4;
         font-family:"SF Mono", Menlo, Consolas, monospace;
         font-size:13.5px; line-height:1.42; white-space:pre-wrap;
         word-break:break-word; }}
  .prompt {{ color:#6ac36a; }}
  .cmd {{ color:#ffffff; }}
  .path {{ color:#61afef; }}
  .out {{ color:#d4d4d4; }}
</style></head>
<body><div class="window">
  <div class="titlebar"><span class="dot red"></span><span class="dot yellow"></span>
  <span class="dot green"></span><span class="title">{title}</span></div>
  <pre><span class="prompt">daria@mac</span> <span class="path">wt-lab10-10express-ostashevskaya</span> % <span class="cmd">{command}</span>
<span class="out">{output}</span></pre>
</div></body></html>"""


def make(name, title, command, output_file, tail=None, head=None):
    output = (TERM / output_file).read_text(encoding="utf-8").rstrip()
    if tail:
        output = "\n".join(output.splitlines()[-tail:])
    if head:
        output = "\n".join(output.splitlines()[:head])
    html_text = TEMPLATE.format(
        title=html.escape(title),
        command=html.escape(command),
        output=html.escape(output),
    )
    path = TMP / f"{name}.html"
    path.write_text(html_text, encoding="utf-8")
    return path, name


def main():
    jobs = [
        ("term-01-versions", "Терминал — версии Node.js и npm",
         "node --version && npm --version", "versions.txt", None, None),
        ("term-02-install", "Терминал — установка зависимостей",
         "npm install", "npm-install.txt", None, None),
        ("term-03-structure", "Терминал — структура проекта",
         "tree -L 3", "structure.txt", None, None),
        ("term-04-schema", "Терминал — применение db/schema.sql",
         'psql "$DATABASE_URL" -f db/schema.sql', "schema-apply.txt", None, None),
        ("term-05-psql-columns", "Терминал — структура таблицы Products",
         'psql "$DATABASE_URL" -c \'\\d "Products"\'', "psql-schema.txt", None, None),
        ("term-06-psql-products", "Терминал — данные таблицы Products",
         'psql "$DATABASE_URL" -f docs/db-check.sql', "psql-data.txt", None, None),
        ("term-07-server", "Терминал — запуск сервера",
         "npm start", "server-start.txt", None, None),
        ("term-08-root", "Терминал — GET /",
         "curl -sS -w '\\nHTTP %{http_code}\\n' http://localhost:3000/",
         "api-root.txt", None, None),
        ("term-09-info", "Терминал — GET /api/info",
         "curl -sS http://localhost:3000/api/info",
         "api-info.txt", None, None),
        ("term-10-db-test", "Терминал — GET /api/db-test",
         "curl -sS http://localhost:3000/api/db-test",
         "api-db-test.txt", None, None),
        ("term-11-list", "Терминал — GET /api/products",
         "curl -sS http://localhost:3000/api/products",
         "api-list.txt", None, None),
        ("term-12-one", "Терминал — GET /api/products/1",
         "curl -sS http://localhost:3000/api/products/1",
         "api-one.txt", None, None),
        ("term-13-search", "Терминал — поиск товаров",
         "curl -sS -G --data-urlencode 'name=ноутбук' \\\n"
         "  http://localhost:3000/api/products/search",
         "api-search.txt", None, None),
        ("term-14-create", "Терминал — создание товара",
         "curl -sS -X POST http://localhost:3000/api/products \\\n"
         "  -H 'Content-Type: application/json' \\\n"
         "  -d '{\"name\":\"Клавиатура\", ...}'",
         "api-create.txt", None, None),
        ("term-15-update", "Терминал — изменение товара",
         "curl -sS -X PUT http://localhost:3000/api/products/7 \\\n"
         "  -H 'Content-Type: application/json' \\\n"
         "  -d '{\"name\":\"Клавиатура Pro\", ...}'",
         "api-update.txt", None, None),
        ("term-16-after-update", "Терминал — товар после изменения",
         "curl -sS http://localhost:3000/api/products/7",
         "api-after-update.txt", None, None),
        ("term-17-delete", "Терминал — удаление товара",
         "curl -sS -X DELETE http://localhost:3000/api/products/7",
         "api-delete.txt", None, None),
        ("term-18-deleted", "Терминал — товар после удаления",
         "curl -sS http://localhost:3000/api/products/7",
         "api-deleted-404.txt", None, None),
        ("term-19-validation", "Терминал — ошибка валидации",
         "curl -sS -X POST http://localhost:3000/api/products \\\n"
         "  -H 'Content-Type: application/json' -d '{\"price\":150}'",
         "api-validation.txt", None, None),
        ("term-20-404", "Терминал — неизвестный маршрут",
         "curl -sS http://localhost:3000/test", "api-404.txt", None, None),
        ("term-21-bad-json", "Терминал — некорректный JSON",
         "curl -sS -X POST http://localhost:3000/api/products \\\n"
         "  -H 'Content-Type: application/json' -d '{\"price\": }'",
         "api-bad-json.txt", None, None),
        ("term-22-docker-build", "Терминал — сборка Docker-образа",
         "docker build -t wt-lab10-10express-ostashevskaya .",
         "docker-build.txt", 12, None),
        ("term-23-docker-ps", "Терминал — запущенные контейнеры",
         "docker ps", "docker-ps.txt", None, None),
        ("term-24-git", "Терминал — Git-репозиторий",
         "git remote -v && git log --oneline", "git-remote.txt", None, None),
        ("term-25-db-chain", "Терминал — проверка цепочки HTTP → SQL → PostgreSQL",
         "cat docs/db-crud-demo-local.txt", "db-chain.txt", None, None),
    ]

    chrome = Chrome()
    try:
        for name, title, command, output_file, tail, head in jobs:
            path, _ = make(name, title, command, output_file, tail, head)
            chrome.open(path.as_uri())
            chrome.screenshot(str(OUT / f"{name}.png"), full=True)
            print(name)
    finally:
        chrome.close()


if __name__ == "__main__":
    main()
