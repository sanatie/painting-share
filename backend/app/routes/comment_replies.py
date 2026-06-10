# 评论追评接口
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.user import User, Comment, CommentReply, Notification, Painting
from app.schemas.comment_reply import CommentReplyCreate, CommentReplyResponse
from app.schemas.comment import CommentAuthor
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/comment-replies", tags=["评论追评"])


@router.post("/", response_model=CommentReplyResponse, summary="创建评论追评")
def create_reply(reply_data: CommentReplyCreate, current_user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    comment = db.query(Comment).filter(Comment.id == reply_data.comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="评论不存在")

    new_reply = CommentReply(
        content=reply_data.content,
        author_id=current_user.id,
        comment_id=reply_data.comment_id
    )
    db.add(new_reply)
    db.commit()
    db.refresh(new_reply)
    # 创建通知给原评论作者（如果不是自己追评自己）
    if comment.author_id != current_user.id:
        notif = Notification(user_id=comment.author_id, from_user_id=current_user.id, type="comment",
                             content=reply_data.content[:100], target_type="painting")
        db.add(notif); db.commit()
    return new_reply


@router.get("/comment/{comment_id}", response_model=List[CommentReplyResponse], summary="获取评论的追评列表")
def get_replies(comment_id: int, db: Session = Depends(get_db)):
    replies = db.query(CommentReply).filter(CommentReply.comment_id == comment_id).all()
    result = []
    for reply in replies:
        author = db.query(User).filter(User.id == reply.author_id).first()
        reply_data = CommentReplyResponse.from_orm(reply)
        if author:
            reply_data.author = CommentAuthor.from_orm(author)
        result.append(reply_data)
    return result


@router.delete("/{reply_id}", summary="删除评论追评")
def delete_reply(reply_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reply = db.query(CommentReply).filter(CommentReply.id == reply_id).first()
    if not reply:
        raise HTTPException(status_code=404, detail="追评不存在")
    if reply.author_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权删除此追评")
    db.delete(reply)
    db.commit()
    return {"message": "删除成功"}
