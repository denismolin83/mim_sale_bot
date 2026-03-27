---
name: fastapi-expert
description: Guides FastAPI endpoint design with async handlers, Pydantic request/response models, explicit status_code, try/except around I/O with HTTPException, and endpoint docstrings. Use when adding or editing FastAPI routes, API handlers, or REST endpoints in this project.
---

# FastAPI Expert

## When to apply

Use these rules whenever you create or change FastAPI route handlers (`@app.get`, `@router.post`, etc.).

## Endpoint rules

1. **Async handlers** — Declare every path operation with `async def`, not plain `def`, unless the project already standardizes otherwise for a specific legacy module.

2. **Pydantic I/O** — Use dedicated `BaseModel` classes for request bodies, query/path bundles where it helps clarity, and response payloads. Avoid untyped `dict`/`Any` for public API shapes when models are practical.

3. **Explicit `status_code`** — Set `status_code` on the decorator when it is not the default (e.g. `201` for successful creation, `204` for empty success, `404` when raising is not the only signal, etc.).

4. **I/O errors** — Wrap database calls and external HTTP/client calls in `try`/`except`. Map failures to `HTTPException` with an appropriate status (e.g. `503` for upstream timeout, `502` for bad gateway, `404` for missing rows) and a safe, non-sensitive `detail`. Do not leak stack traces or secrets in `detail`.

5. **Docstrings** — Each endpoint function should have a short docstring (one or two lines) stating what it does, not redundant parameter noise already covered by types.

## Minimal pattern

```python
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

router = APIRouter()


class ItemCreate(BaseModel):
    name: str


class ItemRead(BaseModel):
    id: int
    name: str


@router.post("/items", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
async def create_item(payload: ItemCreate) -> ItemRead:
    """Create an item and return its persisted representation."""
    try:
        # db_or_client_call(...)
        return ItemRead(id=1, name=payload.name)
    except Exception as exc:  # narrow exceptions in real code when possible
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Temporary failure creating item",
        ) from exc
```

## Notes

- Prefer narrowing `except` to expected exception types (driver errors, `httpx` errors, etc.) instead of a broad `Exception` when you know them.
- Use `response_model` for stable OpenAPI output; keep response models separate from internal ORM entities when they differ.
