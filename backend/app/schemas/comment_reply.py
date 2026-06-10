# 评论追评请求/响应模型
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.schemas.comment import CommentAuthor


class CommentReplyBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)


class CommentReplyCreate(CommentReplyBase):
    comment_id: int

    class Config:
        title = "评论追评创建"
        orm_mode = True


class CommentReplyResponse(CommentReplyBase):
    id: int
    author_id: int
    comment_id: int
    created_at: datetime
    author: Optional[CommentAuthor] = None

    class Config:
        title = "评论追评响应"
        orm_mode = True
