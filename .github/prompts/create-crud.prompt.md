---
description: "Generate a complete CRUD resource (model + schema + crud + service + router) for a new entity in the Vladimir's Cabin FastAPI backend."
argument-hint: "EntityName (PascalCase, e.g. 'Category')"
---
Generate a complete CRUD resource for the **{EntityName}** entity. Create or update the following files:

1. **`app/models/{entity_snake}.py`** — SQLAlchemy ORM model
2. **`app/schemas/{entity_snake}.py`** — Pydantic request/response schemas
3. **`app/crud/{entity_snake}.py`** — CRUD operations (extend CRUDBase)
4. **`app/services/{entity_snake}_service.py`** — Business logic + transaction management
5. **`app/routers/{entity_snake}s.py`** — FastAPI router (thin, delegates to service)

Follow ALL conventions from `.github/instructions/project-conventions.instructions.md`:
- Directory structure, naming, type annotations (Python 3.11+, `str | None`)
- Unified response format via `success_response()`
- All DB ops in CRUD layer; services use the ``@transactional`` decorator on write functions
- PATCH for partial updates, POST returns 201, all functions async
- All tables include `id`, `created_at`, `updated_at`

Ask the user for:
- Entity name (PascalCase)
- Fields with types
- Whether it belongs to a parent resource (scoped routes)

Example for `Category`:

**app/models/category.py**
```python
from datetime import datetime
from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    icon: Mapped[str | None] = mapped_column(String(128))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
```

**app/crud/category.py**
```python
from app.crud.base import CRUDBase
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate

class CRUDCategory(CRUDBase[Category, CategoryCreate, CategoryUpdate]):
    pass

crud_category = CRUDCategory(Category)
```

**app/services/category_service.py**
```python
from app.crud.category import crud_category
from app.utils.transaction import transactional

@transactional
async def create_category(db, payload):
    return await crud_category.create(db, obj_in=payload)
```
