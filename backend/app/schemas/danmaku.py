# 弹幕请求/响应模型
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DanmakuCreate(BaseModel):
    video_id: int = Field(..., description="视频ID")
    content: str = Field(..., min_length=1, max_length=100, description="弹幕内容")
    time_position: float = Field(0, description="弹幕出现时间（秒）")
    color: str = Field("#FFFFFF", description="弹幕颜色")

    class Config:
        title = "弹幕创建"
        orm_mode = True


class DanmakuResponse(BaseModel):
    id: int
    video_id: int
    user_id: int
    content: str
    time_position: float
    color: str
    created_at: datetime
    owner_name: Optional[str] = None
    owner_avatar: Optional[str] = None

    class Config:
        title = "弹幕响应"
        orm_mode = True
