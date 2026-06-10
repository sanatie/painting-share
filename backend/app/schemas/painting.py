# 涂装作品请求/响应模型
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
import json
from app.schemas.user import UserBrief


class PaintingBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field("", max_length=2000)
    image_url: str
    tags: Optional[List[str]] = []
    category: str = "other"
    netdisk_url: Optional[str] = ""
    netdisk_key: Optional[str] = ""


class PaintingCreate(PaintingBase):
    class Config:
        title = "作品创建"
        orm_mode = True


class PaintingUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    image_url: Optional[str] = None
    tags: Optional[List[str]] = None
    category: Optional[str] = None
    is_public: Optional[bool] = None
    netdisk_url: Optional[str] = ""
    netdisk_key: Optional[str] = ""

    class Config:
        title = "作品更新"
        orm_mode = True


class PaintingResponse(PaintingBase):
    id: int
    owner_id: int
    view_count: int = 0
    is_public: bool = True
    status: str = "pending"
    created_at: datetime
    updated_at: Optional[datetime] = None
    owner: Optional[UserBrief] = None

    @validator("tags", pre=True, always=True)
    def parse_tags(cls, v):
        """将逗号分隔字符串或 JSON 字符串转换为列表"""
        if isinstance(v, str):
            if not v:
                return []

            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
                return []
            except json.JSONDecodeError:
                return [tag.strip() for tag in v.split(",") if tag.strip()]

        return v if v is not None else []

    class Config:
        title = "作品响应"
        orm_mode = True