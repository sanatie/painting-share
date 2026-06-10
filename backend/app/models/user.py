# 用户模型
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime, timezone, timedelta

# 使用东八区（北京时间）
TZ_CN = timezone(timedelta(hours=8))

def now_cn():
    return datetime.now(TZ_CN).replace(tzinfo=None)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    avatar_url = Column(String(255), default=None)
    bio = Column(Text, default="")
    role = Column(String(20), default="user")  # 添加角色字段：user, admin, support
    created_at = Column(DateTime, default=now_cn)
    is_active = Column(Boolean, default=True)

    paintings = relationship("Painting", back_populates="owner")
    comments = relationship("Comment", back_populates="author")
    likes = relationship("Like", back_populates="user")
    # 修改 relationship，明确指定外键
    support_messages = relationship("SupportMessage",
                                   back_populates="user",
                                   foreign_keys="SupportMessage.user_id")
    notifications = relationship("Notification", back_populates="user", foreign_keys="Notification.user_id")


class Painting(Base):
    __tablename__ = "paintings"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    image_url = Column(String(500), nullable=False)
    tags = Column(String(500), default="")
    category = Column(String(50), default="其他")
    owner_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=now_cn)
    updated_at = Column(DateTime, default=now_cn, onupdate=now_cn)
    view_count = Column(Integer, default=0)
    is_public = Column(Boolean, default=True)
    netdisk_url = Column(String(500), default="")
    netdisk_key = Column(String(200), default="")
    status = Column(String(20), default="pending")  # pending, active, banned

    owner = relationship("User", back_populates="paintings")
    comments = relationship("Comment", back_populates="painting")
    likes = relationship("Like", back_populates="painting")


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"))
    painting_id = Column(Integer, ForeignKey("paintings.id"))
    created_at = Column(DateTime, default=now_cn)

    author = relationship("User", back_populates="comments")
    painting = relationship("Painting", back_populates="comments")
    replies = relationship("CommentReply", back_populates="comment", cascade="all, delete-orphan")
    likes = relationship("CommentLike", back_populates="comment", cascade="all, delete-orphan")


class CommentReply(Base):
    __tablename__ = "comment_replies"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"))
    comment_id = Column(Integer, ForeignKey("comments.id"))
    created_at = Column(DateTime, default=now_cn)

    author = relationship("User")
    comment = relationship("Comment", back_populates="replies")


class CommentLike(Base):
    __tablename__ = "comment_likes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    comment_id = Column(Integer, ForeignKey("comments.id"))
    created_at = Column(DateTime, default=now_cn)

    user = relationship("User")
    comment = relationship("Comment", back_populates="likes")


class Like(Base):
    __tablename__ = "likes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    painting_id = Column(Integer, ForeignKey("paintings.id"))
    like_type = Column(String(20), default="normal")  # 'awesome' 或 'normal'
    created_at = Column(DateTime, default=now_cn)

    user = relationship("User", back_populates="likes")
    painting = relationship("Painting", back_populates="likes")


class SupportMessage(Base):
    __tablename__ = "support_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # 添加发送者ID（客服ID）
    message_content = Column(Text, nullable=False)
    message_type = Column(String(20), default="text")  # text, emoji, quick_reply
    sender = Column(String(10), nullable=False)  # user or support
    created_at = Column(DateTime, default=now_cn)

    # 明确指定外键关系
    user = relationship("User", back_populates="support_messages", foreign_keys=[user_id])
    sender_user = relationship("User", foreign_keys=[sender_id])


class UserActivity(Base):
    __tablename__ = "user_activities"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    activity_type = Column(String(20), nullable=False)  # checkin, login, publish
    activity_date = Column(String(10), nullable=False)  # YYYY-MM-DD
    count = Column(Integer, default=1)  # 当天该类型活动次数
    created_at = Column(DateTime, default=now_cn)

    user = relationship("User")


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    video_url = Column(String(500), nullable=False)  # 视频文件路径
    cover_url = Column(String(500), default="")  # 封面图路径
    tags = Column(String(500), default="")
    category = Column(String(50), default="其他")  # 教程、展示、评测
    owner_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=now_cn)
    updated_at = Column(DateTime, default=now_cn, onupdate=now_cn)
    view_count = Column(Integer, default=0)
    is_public = Column(Boolean, default=True)
    duration = Column(String(20), default="")  # 视频时长，如 "15:32"
    status = Column(String(20), default="pending")  # pending, active, banned

    owner = relationship("User")


class Danmaku(Base):
    """弹幕模型"""
    __tablename__ = "danmaku"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(String(100), nullable=False)
    time_position = Column(Integer, nullable=False)  # 弹幕出现时间（秒）
    color = Column(String(20), default="#FFFFFF")  # 弹幕颜色
    created_at = Column(DateTime, default=now_cn)

    owner = relationship("User")


class Favorite(Base):
    """收藏模型"""
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_type = Column(String(20), nullable=False)  # painting 或 video
    target_id = Column(Integer, nullable=False)  # 作品ID或视频ID
    created_at = Column(DateTime, default=now_cn)

    user = relationship("User")


class Notification(Base):
    """站内通知模型"""
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    from_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    type = Column(String(20), nullable=False)
    content = Column(Text, nullable=True)
    target_type = Column(String(20), nullable=True)
    target_id = Column(Integer, nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=now_cn)

    user = relationship("User", back_populates="notifications", foreign_keys=[user_id])
    from_user = relationship("User", foreign_keys=[from_user_id])


class UserAchievement(Base):
    """用户成就模型"""
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    achievement_id = Column(String(50), nullable=False)  # 成就唯一标识
    achievement_name = Column(String(100), nullable=False)  # 成就名称
    achievement_desc = Column(String(255), nullable=False)  # 成就描述
    category = Column(String(20), nullable=False)  # login, publish, favorite, view
    tier = Column(Integer, default=1)  # 成就等级/阶梯
    icon = Column(String(50), default="trophy")  # 图标标识
    unlocked_at = Column(DateTime, default=now_cn)

    user = relationship("User")
