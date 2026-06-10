# 用户请求/响应模型
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱地址")


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="密码")

    class Config:
        title = "用户创建"
        orm_mode = True


class UserLogin(BaseModel):
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")

    class Config:
        title = "用户登录"
        orm_mode = True


class UserResponse(UserBase):
    id: int = Field(..., description="用户ID")
    avatar_url: Optional[str] = Field(None, description="头像URL")
    bio: str = Field("", description="个人简介")
    role: str = Field("user", description="用户角色")
    created_at: datetime = Field(..., description="创建时间")
    is_active: bool = Field(True, description="是否激活")

    class Config:
        title = "用户响应"
        orm_mode = True


class UserBrief(BaseModel):
    """简版用户信息，用于嵌套在其他响应中"""
    id: int = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    avatar_url: Optional[str] = Field(None, description="头像URL")

    class Config:
        title = "用户简要信息"
        orm_mode = True


class Token(BaseModel):
    access_token: str = Field(..., description="访问令牌")
    token_type: str = Field("bearer", description="令牌类型")

    class Config:
        title = "登录令牌"
        orm_mode = True


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = Field(None, description="邮箱地址")
    avatar_url: Optional[str] = Field(None, description="头像URL")
    bio: Optional[str] = Field(None, description="个人简介")

    class Config:
        title = "用户更新"
        orm_mode = True


class PasswordChange(BaseModel):
    old_password: str = Field(..., min_length=6, description="旧密码")
    new_password: str = Field(..., min_length=6, description="新密码")

    class Config:
        title = "修改密码"
        orm_mode = True