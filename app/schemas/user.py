"""
Pydantic schemas for User.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class UserBase(BaseModel):
    nickname: str | None = Field(None, max_length=64)
    avatar_url: str | None = Field(None, max_length=512)


class UserCreate(UserBase):
    """Request: WeChat login — client sends the wx.login() code."""

    code: str


class UserUpdate(UserBase):
    pass


class UserResponse(UserBase):
    id: int
    openid: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
