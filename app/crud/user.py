"""
User CRUD — database operations for the User model.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]):
    """CRUD operations for User."""

    async def get_by_openid(self, db: AsyncSession, openid: str) -> User | None:
        """Find a user by WeChat openid."""
        return await self.get_one(db, User.openid == openid)


crud_user = CRUDUser(User)
