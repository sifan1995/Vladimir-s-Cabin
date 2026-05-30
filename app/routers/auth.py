"""
Auth router — WeChat login endpoint.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.user import TokenResponse, UserCreate
from app.services import user_service
from app.utils.response import success_response

router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])


@router.post("/login", summary="WeChat Login")
async def login(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    """Exchange WeChat code for JWT token and user info."""
    result = await user_service.wechat_login(db, payload)
    return success_response(data=result)
