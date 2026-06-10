from fastapi import APIRouter, Depends, HTTPException, Request, status, UploadFile, File, Form
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from app.database import get_db
from app.models.user import User, Video
from app.schemas.video import VideoCreate, VideoUpdate, VideoResponse
from app.dependencies import get_current_user, get_admin_or_support_user
from app.utils.file_handler import save_video_file, save_image_file
from app.routes.achievements import check_and_unlock_achievements
from datetime import datetime, timezone, timedelta

TZ_CN = timezone(timedelta(hours=8))


def now_cn():
    return datetime.now(TZ_CN).replace(tzinfo=None)


router = APIRouter(prefix="/api/videos", tags=["视频管理"])

# 浏览量防刷：记录已访问的 IP（video_id -> set of IPs）
_viewed_ips: dict[int, set] = {}


@router.post("/", response_model=VideoResponse, summary="创建视频记录")
def create_video(
    video_data: VideoCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_video = Video(**video_data.dict(), owner_id=current_user.id)
    db.add(new_video)
    db.commit()
    db.refresh(new_video)
    return new_video


@router.post("/upload", response_model=VideoResponse, summary="上传视频（含封面）")
async def upload_video(
    video: UploadFile = File(...),
    title: str = Form(...),
    category: str = Form("其他"),
    description: str = Form(""),
    tags: str = Form(""),
    duration: str = Form(""),
    is_public: bool = Form(True),
    cover: UploadFile = File(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """上传视频文件并创建视频记录，可选上传封面图"""
    try:
        video_url = await save_video_file(video)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    cover_url = ""
    if cover and cover.filename:
        try:
            cover_url = await save_image_file(cover)
        except ValueError as e:
            # 封面上传失败不影响视频上传
            print(f"封面上传失败: {e}")

    new_video = Video(
        title=title,
        category=category,
        description=description,
        video_url=video_url,
        cover_url=cover_url,
        tags=tags,
        duration=duration,
        is_public=is_public,
        owner_id=current_user.id,
        status="pending"
    )

    db.add(new_video)
    db.commit()
    db.refresh(new_video)

    return new_video


@router.get("/", response_model=List[VideoResponse], summary="获取视频列表")
def get_videos(
    skip: int = 0,
    limit: int = 10,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Video).filter(
        Video.is_public == True,
        Video.status == "active"
    ).options(joinedload(Video.owner))

    if category:
        query = query.filter(Video.category == category)

    return query.order_by(Video.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/my", response_model=List[VideoResponse], summary="获取我的视频")
def get_my_videos(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(Video).filter(
        Video.owner_id == current_user.id
    ).options(
        joinedload(Video.owner)
    ).order_by(
        Video.created_at.desc()
    ).all()


@router.get("/{video_id}", response_model=VideoResponse, summary="获取视频详情")
def get_video(
    video_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    video = db.query(Video).options(
        joinedload(Video.owner)
    ).filter(
        Video.id == video_id
    ).first()

    if not video:
        raise HTTPException(status_code=404, detail="视频不存在")

    # 浏览量防刷：基于 IP 去重，同一 IP 对同一视频只计一次
    client_ip = request.client.host

    if video_id not in _viewed_ips:
        _viewed_ips[video_id] = set()

    if client_ip not in _viewed_ips[video_id]:
        _viewed_ips[video_id].add(client_ip)
        video.view_count += 1
        db.commit()

        # 视频观看量增加后，检查视频作者观看量成就
        check_and_unlock_achievements(video.owner_id, db)

    return video


@router.put("/{video_id}", response_model=VideoResponse, summary="更新视频信息")
def update_video(
    video_id: int,
    video_data: VideoUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    video = db.query(Video).filter(Video.id == video_id).first()

    if not video:
        raise HTTPException(status_code=404, detail="视频不存在")

    if video.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权修改此视频")

    for key, value in video_data.dict(exclude_unset=True).items():
        setattr(video, key, value)

    video.updated_at = now_cn()
    db.commit()

    return video


@router.put("/{video_id}/upload", response_model=VideoResponse, summary="更新视频（含文件）")
async def update_video_with_files(
    video_id: int,
    video: UploadFile = File(None),
    title: str = Form(...),
    category: str = Form("其他"),
    description: str = Form(""),
    tags: str = Form(""),
    duration: str = Form(""),
    is_public: bool = Form(True),
    cover: UploadFile = File(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新视频信息，可选替换视频文件或封面"""
    existing = db.query(Video).filter(Video.id == video_id).first()

    if not existing:
        raise HTTPException(status_code=404, detail="视频不存在")

    if existing.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权修改此视频")

    if video and video.filename:
        try:
            existing.video_url = await save_video_file(video)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

    if cover and cover.filename:
        try:
            existing.cover_url = await save_image_file(cover)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"封面上传失败: {e}")

    existing.title = title
    existing.category = category
    existing.description = description
    existing.tags = tags
    existing.duration = duration
    existing.is_public = is_public
    existing.updated_at = now_cn()

    db.commit()
    db.refresh(existing)

    return existing


@router.delete("/{video_id}", summary="删除视频")
def delete_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    video = db.query(Video).filter(Video.id == video_id).first()

    if not video:
        raise HTTPException(status_code=404, detail="视频不存在")

    if video.owner_id != current_user.id and current_user.role not in ["admin", "support"]:
        raise HTTPException(status_code=403, detail="无权删除此视频")

    db.delete(video)
    db.commit()

    # 清理防刷记录
    _viewed_ips.pop(video_id, None)

    return {"message": "删除成功"}


# ========== 审核管理接口（管理员/客服） ==========

@router.get("/review/list", response_model=List[VideoResponse], summary="获取待审核视频列表")
def get_pending_videos(
    status: Optional[str] = "pending",
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_admin_or_support_user),
    db: Session = Depends(get_db)
):
    """获取指定状态的视频列表，用于审核管理"""
    query = db.query(Video).options(joinedload(Video.owner))

    if status:
        query = query.filter(Video.status == status)

    return query.order_by(Video.created_at.desc()).offset(skip).limit(limit).all()


@router.patch("/{video_id}/status", summary="审核视频（修改状态）")
def review_video(
    video_id: int,
    status: str = Form(...),
    reason: str = Form(""),
    current_user: User = Depends(get_admin_or_support_user),
    db: Session = Depends(get_db)
):
    """审核视频：将状态修改为 active 或 banned"""
    if status not in ["active", "banned", "pending"]:
        raise HTTPException(status_code=400, detail="无效的状态值")

    video = db.query(Video).filter(Video.id == video_id).first()

    if not video:
        raise HTTPException(status_code=404, detail="视频不存在")

    old_status = video.status

    video.status = status
    video.updated_at = now_cn()

    db.commit()
    db.refresh(video)

    # 视频首次审核通过后，检查作者的发布次数成就
    if old_status != "active" and status == "active":
        check_and_unlock_achievements(video.owner_id, db)

    return {
        "message": f"视频已{ '通过审核' if status == 'active' else '被封禁' if status == 'banned' else '设为待审核' }",
        "video": video
    }