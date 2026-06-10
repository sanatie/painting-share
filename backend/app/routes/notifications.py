from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.database import get_db
from app.models.user import User, Painting, Video, Notification
from app.dependencies import get_current_user
from pydantic import BaseModel
from typing import Optional, List

router = APIRouter(prefix="/api/notifications", tags=["通知"])


@router.get("/list")
def get_notifications(
    unread_only: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Notification).filter(Notification.user_id == current_user.id)
    if unread_only:
        query = query.filter(Notification.is_read == False)
    items = query.order_by(Notification.created_at.desc()).limit(50).all()

    result = []
    for n in items:
        from_user = db.query(User).filter(User.id == n.from_user_id).first() if n.from_user_id else None
        title = ""
        if n.target_type == "painting" and n.target_id:
            p = db.query(Painting).filter(Painting.id == n.target_id).first()
            if p:
                title = p.title
        elif n.target_type == "video" and n.target_id:
            v = db.query(Video).filter(Video.id == n.target_id).first()
            if v:
                title = v.title
        result.append({
            "id": n.id,
            "type": n.type,
            "content": n.content,
            "target_type": n.target_type,
            "target_id": n.target_id,
            "target_title": title,
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat() if n.created_at else None,
            "from_user": {
                "id": from_user.id,
                "username": from_user.username,
                "avatar_url": from_user.avatar_url
            } if from_user else None
        })
    return result


@router.get("/unread-count")
def get_unread_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    count = db.query(Notification).filter(
        and_(Notification.user_id == current_user.id, Notification.is_read == False)
    ).count()
    return {"count": count}


@router.put("/read-all")
def mark_all_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db.query(Notification).filter(
        and_(Notification.user_id == current_user.id, Notification.is_read == False)
    ).update({"is_read": True})
    db.commit()
    return {"message": "已全部标记为已读"}


@router.put("/{notification_id}/read")
def mark_as_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    n = db.query(Notification).filter(
        and_(Notification.id == notification_id, Notification.user_id == current_user.id)
    ).first()
    if not n:
        raise HTTPException(status_code=404, detail="通知不存在")
    n.is_read = True
    db.commit()
    return {"message": "已读"}