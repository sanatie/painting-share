# 点赞请求/响应模型
from pydantic import BaseModel
from datetime import datetime


class LikeCreate(BaseModel):
    painting_id: int
    like_type: str = "normal"  # "awesome" 或 "normal"

    class Config:
        title = "点赞创建"
        orm_mode = True


class LikeResponse(BaseModel):
    id: int
    user_id: int
    painting_id: int
    like_type: str
    created_at: datetime

    class Config:
        title = "点赞响应"
        orm_mode = True
