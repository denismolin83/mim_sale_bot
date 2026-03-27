# ROADMAP

## Planned

- Подключить реальный `territoryId` из выгрузки/справочников, а не дефолт из `.env`.
- Добавить интеграционный тест с PostgreSQL контейнером.
- Добавить endpoint для ручного триггера синхронизации и просмотра последних событий.

## In Progress

- Базовый контур FastAPI + ARQ + Aiogram + PostgreSQL + Redis.

## Done

- Создан production-oriented каркас проекта.
- Добавлены модели БД: `ingest_runs`, `commodity_state`, `notify_events`, `order_intents`.
- Реализован парсер и фильтрация выгрузки (sellout/подстрока/остаток >= 4).
- Реализована базовая интеграция заказа через MIM API v2 (`token -> order -> item`).
- Добавлены Dockerfile и docker-compose для Timeweb Cloud.
- Добавлены базовые тесты парсинга и заказа.

## Risks

- В выгрузке может отсутствовать `TERRITORY_ID`, потребуется отдельный маппинг территорий.
- Поле `stockType` требует валидации по фактическому enum MIM в тестовом окружении.
- Для 50-60k позиций может потребоваться оптимизация upsert через bulk SQL.
