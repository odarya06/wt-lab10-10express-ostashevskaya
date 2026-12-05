#!/usr/bin/env bash
#
# WT-10. Проверка REST API.
#
# Запуск:
#   BASE_URL=http://localhost:3000 bash docs/api-test.sh
#
# Для запуска нужны curl и python3 (python3 используется только для
# извлечения идентификатора созданного товара).

set -u

BASE_URL="${BASE_URL:-http://localhost:3000}"

section() {
  printf '\n============================================================\n'
  printf '%s\n' "$1"
  printf '============================================================\n'
}

request() {
  local method="$1"
  local path="$2"
  local data="${3-}"
  local response body code

  printf '\n### %s %s\n' "$method" "$path"

  if [ -n "$data" ]; then
    response=$(curl -sS -X "$method" "$BASE_URL$path" \
      -H "Content-Type: application/json" \
      -d "$data" \
      -w $'\n%{http_code}')
  else
    response=$(curl -sS -X "$method" "$BASE_URL$path" \
      -w $'\n%{http_code}')
  fi

  code="${response##*$'\n'}"
  body="${response%$'\n'*}"

  printf '%s\n' "$body"
  printf 'HTTP %s\n' "$code"
}

section "1. Проверка сервера"
request GET "/"

section "2. Информация о приложении"
request GET "/api/info"

section "3. Проверка подключения к PostgreSQL"
request GET "/api/db-test"

section "4. Список товаров"
request GET "/api/products"

section "5. Товар по идентификатору"
request GET "/api/products/1"

section "6. Поиск по наименованию"
printf '\n### GET /api/products/search?name=ноутбук\n'
curl -sS --get --data-urlencode "name=ноутбук" \
  "$BASE_URL/api/products/search" -w $'\nHTTP %{http_code}\n'

section "7. Создание товара"
CREATE_RESPONSE=$(curl -sS -X POST "$BASE_URL/api/products" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Клавиатура",
    "category": "Аксессуары",
    "price": 150,
    "isAvailable": true,
    "description": "Механическая клавиатура"
  }')

printf '%s\n' "$CREATE_RESPONSE"
PRODUCT_ID=$(printf '%s' "$CREATE_RESPONSE" | python3 -c \
  'import json, sys; print(json.load(sys.stdin)["Id"])' 2>/dev/null || true)

if [ -z "${PRODUCT_ID:-}" ]; then
  printf '\nНе удалось получить Id созданного товара. Проверка остановлена.\n'
  exit 1
fi

printf 'HTTP 201 (создан товар Id=%s)\n' "$PRODUCT_ID"

section "8. Изменение товара Id=$PRODUCT_ID"
request PUT "/api/products/$PRODUCT_ID" '{
  "name": "Клавиатура Pro",
  "category": "Аксессуары",
  "price": 220,
  "isAvailable": true,
  "description": "Обновлённое описание"
}'

section "9. Проверка товара после изменения"
request GET "/api/products/$PRODUCT_ID"

section "10. Удаление товара Id=$PRODUCT_ID"
request DELETE "/api/products/$PRODUCT_ID"

section "11. Проверка, что товар удалён"
request GET "/api/products/$PRODUCT_ID"

section "12. Валидация: неполные данные"
request POST "/api/products" '{
  "price": 150
}'

section "13. Проверка тестового POST-маршрута"
request POST "/api/test" '{
  "name": "Ноутбук",
  "price": 2500
}'

section "14. Неизвестный маршрут"
request GET "/test"

section "15. Некорректный JSON"
printf '\n### POST /api/products (некорректный JSON)\n'
curl -sS -X POST "$BASE_URL/api/products" \
  -H "Content-Type: application/json" \
  -d '{"name": "Товар", "price": }' \
  -w $'\nHTTP %{http_code}\n'

printf '\nПроверка завершена.\n'
