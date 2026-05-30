"""
Database connection and session management using SQLAlchemy async.
"""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = create_async_engine(settings.database_url, echo=settings.DEBUG)

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    """Base class for all ORM models."""

    pass


async def get_db() -> AsyncSession:
    """
    FastAPI dependency that yields a database session.

    The session is NOT auto-committed — services must use
    `async with transaction(db):` to demarcate transaction boundaries.
    This gives services full control over commit / rollback.
    """
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()
