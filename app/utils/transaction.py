"""
Transaction manager — explicit commit / rollback demarcation for services.

Two styles:
  1. @transactional decorator — preferred for simple write operations
  2. async with transaction(db): — for partial transaction control
"""

from contextlib import asynccontextmanager
from functools import wraps
from typing import Callable, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession

F = TypeVar("F", bound=Callable)


def transactional(func: F) -> F:
    """
    Decorator: wrap the entire async function body in a transaction.

    The FIRST positional argument must be ``db: AsyncSession``.
    Commits on clean return, rolls back on ANY exception (including AppException).

    Usage::

        @transactional
        async def create_user(db: AsyncSession, ...) -> UserResponse:
            user = await crud_user.create(db, ...)
            if business_rule_fails:
                raise BadRequestException("...")   # → rollback
            return UserResponse.model_validate(user)  # → commit
    """

    @wraps(func)
    async def wrapper(*args, **kwargs):
        db = args[0] if args else None
        if not isinstance(db, AsyncSession):
            raise TypeError(
                f"@transactional requires first argument to be AsyncSession, got {type(db)}"
            )

        async with transaction(db):
            return await func(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


@asynccontextmanager
async def transaction(db: AsyncSession):
    """
    Transaction context manager.  Prefer the ``@transactional`` decorator for
    whole-function writes; use this context manager only when you need to
    keep part of the function *outside* the transaction (e.g. external API calls).

        async with transaction(db):
            await some_crud.create(db, ...)
            if business_rule_fails:
                raise BadRequestException("...")  # triggers rollback
    """
    try:
        yield
        await db.commit()
    except Exception:
        await db.rollback()
        raise
