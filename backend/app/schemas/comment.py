# 评论请求/响应模型
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class CommentAuthor(BaseModel):
    id: int
    username: str
    avatar_url: Optional[str] = None
    bio: Optional[str] = ""
    role: str = "user"

    class Config:
        title = "评论作者信息"
        orm_mode = True


class CommentReplyBrief(BaseModel):
    id: int
    content: str
    author_id: int
    comment_id: int
    created_at: datetime
    author: Optional[CommentAuthor] = None

    class Config:
        title = "评论追评简要"
        orm_mode = True


class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)


class CommentCreate(CommentBase):
    painting_id: int

    class Config:
        title = "评论创建"
        orm_mode = True


class CommentResponse(CommentBase):
    id: int
    author_id: int
    painting_id: int
    created_at: datetime
    author: Optional[CommentAuthor] = None
    replies: Optional[List[CommentReplyBrief]] = []
    like_count: int = 0

    class Config:
        title = "评论响应"
        orm_mode = True
