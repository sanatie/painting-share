# 评论点赞请求/响应模型
from pydantic import BaseModel
from datetime import datetime


class CommentLikeCreate(BaseModel):
    comment_id: int

    class Config:
        title = "评论点赞创建"
        orm_mode = True


class CommentLikeResponse(BaseModel):
    id: int
    user_id: int
    comment_id: int
    created_at: datetime

    class Config:
        title = "评论点赞响应"
        orm_mode = True


class CommentLikeStats(BaseModel):
    comment_id: int
    like_count: int
    is_liked: bool = False

    class Config:
        title = "评论点赞统计"
        orm_mode = True
