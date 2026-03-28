# Тесты API платежей

## Установка

Установите зависимости для тестирования:

```bash
make test-install
# или
pip install -r api-gateway/requirements-test.txt
```

## Запуск тестов

Убедитесь, что сервисы запущены:

```bash
make up
```

Запустите все тесты:

```bash
make test
# или
pytest api-gateway/tests/ -v
```

## Доступные тесты

1. **test_create_payment_success** - Создание платежа
2. **test_create_payment_idempotency** - Проверка идемпотентности
3. **test_get_payment_by_id** - Получение платежа по ID
4. **test_create_payment_without_api_key** - Проверка защиты API ключом
5. **test_create_payment_without_idempotency_key** - Проверка обязательности idempotency-key
6. **test_stress_multiple_payments** - Стресс-тест с множественными платежами
7. **test_get_nonexistent_payment** - Получение несуществующего платежа

## Запуск отдельного теста

```bash
pytest api-gateway/tests/test_payments_api.py::test_create_payment_success -v
```

## Очистка БД перед тестами

```bash
docker compose exec pg psql -U postgres -d payments_db -c "TRUNCATE TABLE payments RESTART IDENTITY CASCADE;"
```
