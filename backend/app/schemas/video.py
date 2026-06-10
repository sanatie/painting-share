# 视频请求/响应模型
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
import json
from app.schemas.user import UserBrief


class VideoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field("", max_length=2000)
    video_url: str
    cover_url: Optional[str] = ""
    tags: Optional[List[str]] = []
    category: str = "其他"
    duration: Optional[str] = ""
    is_public: Optional[bool] = True


class VideoCreate(VideoBase):
    class Config:
        title = "视频创建"
        orm_mode = True


class VideoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    video_url: Optional[str] = None
    cover_url: Optional[str] = None
    tags: Optional[List[str]] = None
    category: Optional[str] = None
    duration: Optional[str] = None
    is_public: Optional[bool] = None
    status: Optional[str] = None

    class Config:
        title = "视频更新"
        orm_mode = True


class VideoResponse(VideoBase):
    id: int
    owner_id: int
    view_count: int = 0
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
        title = "视频响应"
        orm_mode = True