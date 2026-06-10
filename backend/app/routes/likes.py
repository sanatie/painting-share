# 点赞接口

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, Painting, Like, Notification
from app.schemas.like import LikeCreate, LikeResponse
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/likes", tags=["点赞管理"])

@router.post("/", response_model=LikeResponse, summary="点赞作品")
def like_painting(like_data: LikeCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(Like).filter(Like.user_id == current_user.id, Like.painting_id == like_data.painting_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="已经点赞过")

    if like_data.like_type not in ["awesome", "normal"]:
        raise HTTPException(status_code=400, detail="无效的点赞类型")

    painting = db.query(Painting).filter(Painting.id == like_data.painting_id).first()
    if not painting:
        raise HTTPException(status_code=404, detail="作品不存在")

    new_like = Like(user_id=current_user.id, painting_id=like_data.painting_id, like_type=like_data.like_type)
    db.add(new_like)
    db.commit()
    db.refresh(new_like)

    # 创建通知给作品作者
    if painting.owner_id != current_user.id:
        notif = Notification(
            user_id=painting.owner_id,
            from_user_id=current_user.id,
            type="like",
            content=like_data.like_type or "normal",
            target_type="painting",
            target_id=painting.id
        )
        db.add(notif)
        db.commit()

    return new_like


@router.get("/painting/{painting_id}/stats", summary="获取点赞统计")
def get_likes_stats(painting_id: int, db: Session = Depends(get_db)):
    awesome_count = db.query(Like).filter(Like.painting_id == painting_id, Like.like_type == "awesome").count()
    normal_count = db.query(Like).filter(Like.painting_id == painting_id, Like.like_type == "normal").count()
    total_count = awesome_count + normal_count
    return {
        "painting_id": painting_id,
        "awesome_count": awesome_count,
        "normal_count": normal_count,
        "total_count": total_count
    }


@router.delete("/painting/{painting_id}", summary="取消点赞")
def unlike_painting(painting_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    like = db.query(Like).filter(Like.user_id == current_user.id, Like.painting_id == painting_id).first()
    if not like:
        raise HTTPException(status_code=404, detail="未找到点赞记录")
    db.delete(like)
    db.commit()
    return {"message": "取消点赞成功"}


@router.get("/painting/{painting_id}/check", summary="检查是否已点赞")
def check_user_liked(painting_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    like = db.query(Like).filter(Like.user_id == current_user.id, Like.painting_id == painting_id).first()
    if like:
        return {"liked": True, "like_type": like.like_type}
    return {"liked": False, "like_type": None}