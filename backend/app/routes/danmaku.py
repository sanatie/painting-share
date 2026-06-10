# 弹幕路由
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.user import User, Danmaku
from app.schemas.danmaku import DanmakuCreate, DanmakuResponse
from app.dependencies import get_current_user
from typing import List

router = APIRouter(prefix="/api/danmaku", tags=["弹幕管理"])


@router.get("/video/{video_id}", response_model=List[DanmakuResponse], summary="获取视频弹幕列表")
def get_danmaku_list(video_id: int, db: Session = Depends(get_db)):
    """获取指定视频的所有弹幕，按时间位置排序"""
    danmaku_list = (
        db.query(Danmaku)
        .filter(Danmaku.video_id == video_id)
        .options(joinedload(Danmaku.owner))
        .order_by(Danmaku.time_position.asc())
        .all()
    )
    result = []
    for d in danmaku_list:
        result.append(DanmakuResponse(
            id=d.id,
            video_id=d.video_id,
            user_id=d.user_id,
            content=d.content,
            time_position=d.time_position,
            color=d.color,
            created_at=d.created_at,
            owner_name=d.owner.username if d.owner else "未知用户",
            owner_avatar=d.owner.avatar_url if d.owner else None,
        ))
    return result


@router.post("/", response_model=DanmakuResponse, summary="发送弹幕")
def create_danmaku(danmaku_data: DanmakuCreate, current_user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    """发送弹幕"""
    new_danmaku = Danmaku(
        video_id=danmaku_data.video_id,
        user_id=current_user.id,
        content=danmaku_data.content,
        time_position=danmaku_data.time_position,
        color=danmaku_data.color,
    )
    db.add(new_danmaku)
    db.commit()
    db.refresh(new_danmaku)
    db.refresh(new_danmaku, ["owner"])
    return DanmakuResponse(
        id=new_danmaku.id,
        video_id=new_danmaku.video_id,
        user_id=new_danmaku.user_id,
        content=new_danmaku.content,
        time_position=new_danmaku.time_position,
        color=new_danmaku.color,
        created_at=new_danmaku.created_at,
        owner_name=current_user.username,
        owner_avatar=current_user.avatar_url,
    )
