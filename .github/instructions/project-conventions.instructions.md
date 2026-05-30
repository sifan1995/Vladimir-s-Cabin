---
description: "Use when writing Python code, creating API endpoints, defining database models, or organizing project structure for the Vladimir's Cabin FastAPI backend. Covers RESTful API conventions, project directory layout, request/response formats, error handling patterns, and database model standards."
applyTo: "**/*.py"
---
# Vladimir's Cabin — Backend Conventions

## Project Directory Structure

```
app/
├── main.py              # FastAPI entry point, lifespan, CORS, router registration
├── core/                # Config, database engine, security utilities
│   ├── config.py        # Pydantic Settings (env vars)
│   ├── database.py      # SQLAlchemy async engine + session + Base
│   └── security.py      # JWT + password hashing
├── models/              # SQLAlchemy ORM models (one file per entity)
├── schemas/             # Pydantic request/response schemas (one file per entity)
├── crud/                # Pure database operations (one file per entity, extends CRUDBase)
├── routers/             # FastAPI APIRouter instances (one file per resource)
├── services/            # Business logic + transaction management (one file per resource)
└── utils/               # Cross-cutting: deps, exceptions, response helpers, transaction
```

- `core/` — no business logic, only infrastructure
- `models/` — pure ORM definitions, no request/response logic
- `schemas/` — pure Pydantic models with `model_config = {"from_attributes": True}` on response schemas
- `crud/` — pure database operations (no business logic, no commit/rollback)
- `routers/` — thin layer, delegates to services, handles HTTP concerns only
- `services/` — business logic + transaction demarcation, delegates DB ops to crud/

## API Design Conventions

### URL Patterns
- Prefix all routes with `/api/v1/`
- Use plural nouns for collections: `/trips`, `/trips/{trip_id}/expenses`
- Nested resources for ownership: `/trips/{trip_id}/expenses/{expense_id}`

### HTTP Methods
| Method | Path | Action |
|--------|------|--------|
| `POST` | `/api/v1/trips` | Create |
| `GET` | `/api/v1/trips` | List (paginated) |
| `GET` | `/api/v1/trips/{id}` | Retrieve |
| `PATCH` | `/api/v1/trips/{id}` | Partial update |
| `DELETE` | `/api/v1/trips/{id}` | Delete |

- Use `PATCH` for partial updates with `exclude_unset=True`
- Use `PUT` only when replacing an entire resource
- `POST` for creation returns `201` status code

### Unified Response Format

All responses use a standardized envelope:

```json
{
  "code": 0,          // 0 = success, -1 = error
  "message": "ok",
  "data": { ... }     // payload
}
```

- Use `app.utils.response.success_response()` and `error_response()` helpers
- Paginated lists use `paginated_response()` which nests items/total/page/page_size inside `data`
- Never return raw Pydantic models directly — always wrap in `success_response()`

### Error Handling
- Raise `AppException` subclasses (`NotFoundException`, `UnauthorizedException`, `ForbiddenException`, `BadRequestException`) from services
- The global `app_exception_handler` in `main.py` catches them and converts to the standard error format
- Services raise exceptions; routers never catch them

### Authentication
- JWT-based via `Authorization: Bearer <token>` header
- Use `get_current_user` dependency from `app.utils.deps` in protected routes
- WeChat login flow: client sends `code` → server exchanges for openid → returns JWT

## Database Model Conventions

```python
from sqlalchemy.orm import Mapped, mapped_column

class Trip(Base):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
```

- Use SQLAlchemy 2.0 `Mapped` + `mapped_column` style (declarative, type-annotated)
- All tables include `id`, `created_at`, `updated_at` columns
- Table names are plural, lowercase, snake_case
- Model class names are singular, PascalCase
- Relationships use `lazy="selectin"` for async compatibility
- `cascade="all, delete-orphan"` on parent → child relationships

## CRUD Layer & Transaction Management

### CRUD Layer (`app/crud/`)
- **One file per entity**, each extends `CRUDBase[Model, CreateSchema, UpdateSchema]`
- **Pure database operations** — no business logic, no commit, no rollback
- Methods: `get()`, `get_one()`, `get_multi()`, `count()`, `create()`, `update()`, `delete()`
- Instantiate a singleton: `crud_entity = CRUDEntity(Model)`

### Transaction Management
- `get_db` dependency provides a session **without** auto-commit
- **Preferred**: use the `@transactional` decorator on write service functions
- **Fallback**: use `async with transaction(db):` only when the function has work that must stay *outside* the transaction (e.g. external API calls)
- Commit on clean return, rollback on **any** exception (including `AppException`)
- Business logic failures → raise `AppException` → automatic rollback
- Read-only operations do NOT need the decorator

```python
# Preferred — decorator style:
@transactional
async def create_entity(db: AsyncSession, payload: EntityCreate) -> EntityResponse:
    result = await crud_entity.create(db, obj_in=payload)
    if some_business_rule_violated:
        raise BadRequestException("...")   # → rollback
    return EntityResponse.model_validate(result)  # → commit

```

## Naming Conventions
- Files: `snake_case` (e.g., `trip_service.py`)
- Classes: `PascalCase` (e.g., `TripCreate`, `TripResponse`)
- Functions / variables: `snake_case` (e.g., `get_current_user`)
- Router tags: `PascalCase` plural (e.g., `tags=["Trips"]`)
- Database columns: `snake_case`
- URL path segments: `snake_case`

## Enums & Constants
- Define shared enums in `app/constants.py` (e.g., `ExpenseCategory`)
- Use `str | Enum` so values serialize as strings in JSON responses
- SQLAlchemy models use `SAEnum(YourEnum)` for enum columns
- Pydantic schemas reference the same enum type directly

## Type Annotations
- Target Python 3.11+
- Use modern union syntax: `str | None` (not `Optional[str]`)
