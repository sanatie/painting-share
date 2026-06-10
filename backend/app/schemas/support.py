# schemas/support.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class SupportMessageBase(BaseModel):
    message_content: str = Field(..., min_length=1)
    message_type: str = "text"  # text, emoji, quick_reply


class SupportMessageCreate(SupportMessageBase):
    class Config:
        title = "客服消息创建"
        orm_mode = True


class SupportMessageResponse(SupportMessageBase):
    id: int
    user_id: int
    sender_id: Optional[int] = None
    sender: str
    created_at: datetime

    class Config:
        title = "客服消息响应"
        orm_mode = True


class QuickReply(BaseModel):
    id: int
    content: str
    category: str = "default"


class EmojiItem(BaseModel):
    id: str
    emoji: str
    name: str
