"""
User router — profile management.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.schemas.user import UserUpdate
from app.services import user_service
from app.utils.deps import get_current_user
from app.utils.response import success_response

router = APIRouter(prefix="/api/v1/user", tags=["User"])


@router.get("/profile", summary="Get current user profile")
async def get_profile(current_user: User = Depends(get_current_user)):
    """Return the profile of the currently logged-in user."""
    from app.schemas.user import UserResponse

    return success_response(data=UserResponse.model_validate(current_user))


@router.patch("/profile", summary="Update user profile")
async def update_profile(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update nickname and/or avatar of the current user."""
    result = await user_service.update_user(db, current_user, payload)
    return success_response(data=result)
