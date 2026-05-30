"""
User service — handles WeChat login and user management.
All database operations are delegated to the CRUD layer.

- Simple writes use the ``@transactional`` decorator.
- ``wechat_login`` keeps the manual ``async with transaction(db):`` because
  the WeChat API call must happen **outside** the database transaction.
"""

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import create_access_token
from app.crud.user import crud_user
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.utils.exceptions import BadRequestException
from app.utils.transaction import transaction, transactional


async def wechat_login(db: AsyncSession, payload: UserCreate) -> dict:
    """Exchange WeChat code for openid, then find or create user."""
    # Step 1: call WeChat API OUTSIDE the DB transaction (avoids holding a
    #   connection open during a slow external HTTP call).
    openid = await _code_to_openid(payload.code)

    # Step 2: all DB work inside a transaction.
    async with transaction(db):
        user = await crud_user.get_by_openid(db, openid)

        if user is None:
            user = await crud_user.create(
                db,
                obj_in={"openid": openid, "nickname": payload.nickname, "avatar_url": payload.avatar_url},
            )
        else:
            # Update profile if provided
            update_data: dict = {}
            if payload.nickname:
                update_data["nickname"] = payload.nickname
            if payload.avatar_url:
                update_data["avatar_url"] = payload.avatar_url
            if update_data:
                user = await crud_user.update(db, db_obj=user, obj_in=update_data)

    # Step 3: generate JWT (no DB needed).
    token = create_access_token(data={"sub": user.id})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": UserResponse.model_validate(user),
    }


async def _code_to_openid(code: str) -> str:
    """Call WeChat API to exchange login code for openid."""
    url = "https://api.weixin.qq.com/sns/jscode2session"
    params = {
        "appid": settings.WECHAT_APP_ID,
        "secret": settings.WECHAT_APP_SECRET,
        "js_code": code,
        "grant_type": "authorization_code",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params)
        data = resp.json()

    if "errcode" in data and data["errcode"] != 0:
        raise BadRequestException(f"WeChat login failed: {data.get('errmsg', 'unknown error')}")

    return data["openid"]


@transactional
async def update_user(db: AsyncSession, user: User, payload: UserUpdate) -> UserResponse:
    """Update the current user's profile."""
    updated = await crud_user.update(db, db_obj=user, obj_in=payload)
    return UserResponse.model_validate(updated)
