# FastAPI Best Practice Rules

- Все path operation функции объявлять как `async def`.
- Для входа/выхода использовать Pydantic v2 модели.
- Указывать явный `status_code` и `response_model` в декораторах.
- Внешние HTTP и БД вызовы оборачивать в `try/except` с `HTTPException`.
- Использовать `Depends` для внедрения зависимостей (сессии, сервисов, авторизации).
- Поддерживать production-ready структуру: `api/routes`, `services`, `repositories`, `db`, `core`.
