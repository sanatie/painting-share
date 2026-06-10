# 评论点赞接口
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, Comment, CommentLike
from app.schemas.comment_like import CommentLikeStats
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/comment-likes", tags=["评论点赞"])


@router.post("/{comment_id}", summary="点赞评论")
def like_comment(comment_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="评论不存在")

    existing_like = db.query(CommentLike).filter(
        CommentLike.comment_id == comment_id,
        CommentLike.user_id == current_user.id
    ).first()

    if existing_like:
        raise HTTPException(status_code=400, detail="已经点赞过该评论")

    new_like = CommentLike(comment_id=comment_id, user_id=current_user.id)
    db.add(new_like)
    db.commit()

    like_count = db.query(CommentLike).filter(CommentLike.comment_id == comment_id).count()
    return {"message": "点赞成功", "like_count": like_count}


@router.delete("/{comment_id}", summary="取消点赞评论")
def unlike_comment(comment_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    like = db.query(CommentLike).filter(
        CommentLike.comment_id == comment_id,
        CommentLike.user_id == current_user.id
    ).first()

    if not like:
        raise HTTPException(status_code=404, detail="未点赞该评论")

    db.delete(like)
    db.commit()

    like_count = db.query(CommentLike).filter(CommentLike.comment_id == comment_id).count()
    return {"message": "取消点赞成功", "like_count": like_count}


@router.get("/comment/{comment_id}", response_model=CommentLikeStats, summary="获取评论点赞统计")
def get_comment_likes(comment_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="评论不存在")

    like_count = db.query(CommentLike).filter(CommentLike.comment_id == comment_id).count()
    is_liked = db.query(CommentLike).filter(
        CommentLike.comment_id == comment_id,
        CommentLike.user_id == current_user.id
    ).first() is not None

    return CommentLikeStats(comment_id=comment_id, like_count=like_count, is_liked=is_liked)
