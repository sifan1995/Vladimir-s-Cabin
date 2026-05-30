"""
Generic CRUD base class with common database operations.
All database interaction lives here — services delegate to CRUD.
"""

from typing import Any, Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType")
UpdateSchemaType = TypeVar("UpdateSchemaType")


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Base class for CRUD operations on a SQLAlchemy model."""

    def __init__(self, model: type[ModelType]):
        self.model = model

    async def get(self, db: AsyncSession, id: int) -> ModelType | None:
        """Get a single record by primary key."""
        result = await db.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()

    async def get_one(self, db: AsyncSession, *filters) -> ModelType | None:
        """Get a single record matching filters."""
        result = await db.execute(select(self.model).where(*filters))
        return result.scalar_one_or_none()

    async def get_multi(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        filters: list | None = None,
        order_by: list | None = None,
    ) -> list[ModelType]:
        """Get multiple records with pagination and filtering."""
        q = select(self.model).offset(skip).limit(limit)
        if filters:
            q = q.where(*filters)
        if order_by:
            q = q.order_by(*order_by)
        result = await db.execute(q)
        return list(result.scalars().all())

    async def count(self, db: AsyncSession, *filters) -> int:
        """Count records matching filters."""
        q = select(func.count(self.model.id))
        if filters:
            q = q.where(*filters)
        result = await db.execute(q)
        return result.scalar() or 0

    async def create(
        self, db: AsyncSession, *, obj_in: CreateSchemaType | dict, **extra_fields
    ) -> ModelType:
        """Create a new record."""
        if isinstance(obj_in, dict):
            create_data = obj_in
        else:
            create_data = obj_in.model_dump()
        create_data.update(extra_fields)
        db_obj = self.model(**create_data)
        db.add(db_obj)
        await db.flush()
        return db_obj

    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: ModelType,
        obj_in: UpdateSchemaType | dict[str, Any],
    ) -> ModelType:
        """Update an existing record (partial update)."""
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)
        db.add(db_obj)
        await db.flush()
        return db_obj

    async def delete(self, db: AsyncSession, *, db_obj: ModelType) -> None:
        """Delete a record."""
        await db.delete(db_obj)
        await db.flush()
