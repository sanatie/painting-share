# 评论接口
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.user import User, Comment, Painting, CommentReply, CommentLike, Notification
from app.schemas.comment import CommentCreate, CommentResponse, CommentAuthor
from app.schemas.comment_reply import CommentReplyResponse
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/comments", tags=["评论管理"])


@router.post("/", response_model=CommentResponse, summary="创建评论")
def create_comment(comment_data: CommentCreate, current_user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    painting = db.query(Painting).filter(Painting.id == comment_data.painting_id).first()
    if not painting:
        raise HTTPException(status_code=404, detail="作品不存在")

    new_comment = Comment(content=comment_data.content, author_id=current_user.id, painting_id=comment_data.painting_id)
    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)
    # 创建通知给作品作者
    if painting.owner_id != current_user.id:
        notif = Notification(
            user_id=painting.owner_id,
            from_user_id=current_user.id,
            type="comment",
            content=comment_data.content[:100],
            target_type="painting",
            target_id=painting.id
        )
        db.add(notif)
        db.commit()
    return new_comment


@router.get("/painting/{painting_id}", response_model=List[CommentResponse], summary="获取作品评论")
def get_comments(painting_id: int, db: Session = Depends(get_db)):
    comments = db.query(Comment).filter(Comment.painting_id == painting_id).all()
    result = []
    for comment in comments:
        author = db.query(User).filter(User.id == comment.author_id).first()
        comment_data = CommentResponse.from_orm(comment)
        if author:
            comment_data.author = CommentAuthor.from_orm(author)
        # 获取追评
        replies = db.query(CommentReply).filter(CommentReply.comment_id == comment.id).all()
        reply_list = []
        for reply in replies:
            reply_author = db.query(User).filter(User.id == reply.author_id).first()
            reply_data = CommentReplyResponse.from_orm(reply)
            if reply_author:
                reply_data.author = CommentAuthor.from_orm(reply_author)
            reply_list.append(reply_data)
        comment_data.replies = reply_list
        # 获取点赞数
        like_count = db.query(CommentLike).filter(CommentLike.comment_id == comment.id).count()
        comment_data.like_count = like_count
        result.append(comment_data)
    return result


@router.delete("/{comment_id}", summary="删除评论")
def delete_comment(comment_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="评论不存在")
    if comment.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权删除此评论")
    db.delete(comment)
    db.commit()
    return {"message": "删除成功"}
