# Материалы к отчёту WT-10

- `otchet/wt-lab10-ostashevskaya.docx` — отчёт по лабораторной работе;
- `otchet/wt-lab10-ostashevskaya.pdf` — PDF-версия отчёта;
- `screenshots/` — скриншоты кода и фактического вывода команд;
- `terminal/` — сохранённый вывод команд для скриншотов;
- `api-test.sh` — сценарий проверки всех маршрутов API;
- `api-test-local.txt` — фактический вывод проверки API;
- `db-check.sql` — запросы проверки структуры и данных PostgreSQL;
- `db-check-local.txt` — фактический вывод проверки базы данных;
- `db-crud-demo-local.txt` — проверка цепочки HTTP → Express → SQL → PostgreSQL;
- `tools/make-report.py` — сборка отчёта DOCX;
- `tools/render_code.py` — рендер фрагментов кода в изображения;
- `tools/render_terminal.py` — рендер вывода команд в изображения терминала;
- `tools/cdp_shot.py` — вспомогательный клиент headless Chrome.

## Пересборка материалов

```bash
python3 docs/tools/render_code.py
python3 docs/tools/render_terminal.py
python3 docs/tools/make-report.py
```

Проверить API (приложение должно быть запущено):

```bash
BASE_URL=http://localhost:3000 bash docs/api-test.sh
```
