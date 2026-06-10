from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.database import get_db
from app.models.user import User, Painting, Video, Favorite, Notification
from app.dependencies import get_current_user
from app.routes.achievements import check_and_unlock_achievements
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/favorites", tags=["收藏"])


class FavoriteCreate(BaseModel):
    target_type: str
    target_id: int


@router.post("/")
def add_favorite(
    data: FavoriteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if data.target_type not in ["painting", "video"]:
        raise HTTPException(status_code=400, detail="无效的收藏类型")

    existing = db.query(Favorite).filter(
        and_(
            Favorite.user_id == current_user.id,
            Favorite.target_type == data.target_type,
            Favorite.target_id == data.target_id
        )
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="已收藏")

    target = (
        db.query(Painting).filter(Painting.id == data.target_id).first()
        if data.target_type == "painting"
        else db.query(Video).filter(Video.id == data.target_id).first()
    )

    if not target:
        raise HTTPException(status_code=404, detail="目标不存在")

    fav = Favorite(
        user_id=current_user.id,
        target_type=data.target_type,
        target_id=data.target_id
    )

    db.add(fav)
    db.commit()
    db.refresh(fav)

    # 收藏成功后，检查收藏数量成就
    check_and_unlock_achievements(current_user.id, db)

    # 创建通知给作品/视频作者
    owner_id = target.owner_id if hasattr(target, "owner_id") else None

    if owner_id and owner_id != current_user.id:
        notif = Notification(
            user_id=owner_id,
            from_user_id=current_user.id,
            type="favorite",
            target_type=data.target_type,
            target_id=data.target_id
        )
        db.add(notif)
        db.commit()

    return {"message": "收藏成功", "id": fav.id}


@router.delete("/")
def remove_favorite(
    data: FavoriteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    fav = db.query(Favorite).filter(
        and_(
            Favorite.user_id == current_user.id,
            Favorite.target_type == data.target_type,
            Favorite.target_id == data.target_id
        )
    ).first()

    if not fav:
        raise HTTPException(status_code=404, detail="未收藏")

    db.delete(fav)
    db.commit()

    return {"message": "取消收藏成功"}


@router.get("/check")
def check_favorite(
    target_type: str,
    target_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    fav = db.query(Favorite).filter(
        and_(
            Favorite.user_id == current_user.id,
            Favorite.target_type == target_type,
            Favorite.target_id == target_id
        )
    ).first()

    return {"favorited": fav is not None}


@router.get("/list")
def get_favorites(
    target_type: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Favorite).filter(Favorite.user_id == current_user.id)

    if target_type:
        query = query.filter(Favorite.target_type == target_type)

    favorites = query.order_by(Favorite.created_at.desc()).all()

    result = []

    for fav in favorites:
        item = {
            "id": fav.id,
            "target_type": fav.target_type,
            "target_id": fav.target_id,
            "created_at": fav.created_at.isoformat() if fav.created_at else None,
            "title": "",
            "description": "",
            "image_url": "",
            "cover_url": "",
            "owner_name": "",
            "view_count": 0,
            "status": ""
        }

        if fav.target_type == "painting":
            painting = db.query(Painting).filter(Painting.id == fav.target_id).first()

            if painting:
                item.update({
                    "title": painting.title,
                    "description": painting.description,
                    "image_url": painting.image_url,
                    "view_count": painting.view_count,
                    "status": getattr(painting, "status", "active") or "active"
                })

                owner = db.query(User).filter(User.id == painting.owner_id).first()
                if owner:
                    item["owner_name"] = owner.username

        else:
            video = db.query(Video).filter(Video.id == fav.target_id).first()

            if video:
                item.update({
                    "title": video.title,
                    "description": video.description,
                    "cover_url": video.cover_url,
                    "view_count": video.view_count,
                    "status": video.status or "active"
                })

                owner = db.query(User).filter(User.id == video.owner_id).first()
                if owner:
                    item["owner_name"] = owner.username

        result.append(item)

    return result


@router.get("/count")
def get_favorite_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    total = db.query(Favorite).filter(Favorite.user_id == current_user.id).count()

    paintings = db.query(Favorite).filter(
        and_(
            Favorite.user_id == current_user.id,
            Favorite.target_type == "painting"
        )
    ).count()

    videos = db.query(Favorite).filter(
        and_(
            Favorite.user_id == current_user.id,
            Favorite.target_type == "video"
        )
    ).count()

    return {
        "total": total,
        "paintings": paintings,
        "videos": videos
    }