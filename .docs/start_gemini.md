**Role**: Ты — Senior Python Developer и системный архитектор. 
Наша задача — разработать сервис мониторинга цен и автозаказа на FastAPI для работы с API поставщика (SVR Auto).

**Context & API:**
- Документация каталога: https://webmim.svrauto.ru/help/05_developers/catalog/unload
- Swagger (Заказы): https://webmim.svrauto.ru/help/05_developers/swagger
- Тестовая среда: http://mimtest.svrauto.ru/mim/login
- Ключи доступа и прокси для Telegram хранятся в .env.


**Business Logic (Flow):**
1. **Parser:** Раз в 3 часа асинхронно запрашивать остатки через API.
2. **Filtering:** Искать позиции с признаками "старше 3-х лет" или "распродажа".
3. **Database (PostgreSQL + SQLAlchemy):** Сохранять найденные позиции. Если цена снизилась или появилась новая позиция — фиксировать изменение.
4. **Telegram Bot (Aiogram 3):** Отправлять уведомление пользователю об изменениях.
5. **Ordering:** В боте должна быть кнопка "Заказать/Резерв", которая через API поставщика создает заказ.

**Tech Stack:**
Python 3.11+, FastAPI, PostgreSQL, SQLAlchemy (async), Pydantic v2, Alembic, Aiogram 3, Docker, Pytest.

**Задание №1: Подготовка окружения и правил**
Создай структуру проекта и сгенерируй файлы правил для Cursor (.cursorrules или отдельные инструкции):
- documentation-rules: как документировать код (на русском, Google Style Docstrings).
- python-best-practice-rules: соблюдение SOLID, DRY, использование Type Hinting.
- fastapi-best-practice-rules: структура роутов, использование Depends, обработка ошибок.
- roadmap-rules: формат ведения лога разработки.

**Задание №2: Архитектура и Roadmap**
1. Предложи оптимальную структуру папок (предпочтительно Fastapi Production-ready структура).
2. Проанализируй API по ссылкам: как лучше реализовать отслеживание изменений цен (нужна ли таблица price_history)?
3. Составь подробный Roadmap (пошаговый план) реализации.
4. Дай рекомендацию: стоит ли использовать MCP (например, для прямого управления БД через чат) в этом проекте?

**Задание №3: Реализация**
Подготовь requirements.txt и базовый docker-compose.yml (App + Postgres + Redis для задач).