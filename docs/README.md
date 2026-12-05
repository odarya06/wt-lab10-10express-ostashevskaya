# Материалы к отчёту WT-10

- `otchet/wt-lab10-ostashevskaya.docx` — отчёт по лабораторной работе;
- `screenshots/` — ответы API и вывод psql;
- `api-test.sh` — сценарий проверки всех маршрутов API;
- `api-test-local.txt` — фактический вывод проверки API;
- `db-check.sql` — запросы проверки структуры и данных PostgreSQL;
- `db-check-local.txt` — фактический вывод проверки базы данных;
- `db-crud-demo-local.txt` — проверка цепочки HTTP → Express → SQL → PostgreSQL;
- `tools/make-report.py` — сборка отчёта DOCX.

Пересобрать отчёт:

```bash
python3 docs/tools/make-report.py
```

Проверить API (приложение должно быть запущено):

```bash
BASE_URL=http://localhost:3000 bash docs/api-test.sh
```
