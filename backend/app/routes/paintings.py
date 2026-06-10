from fastapi import APIRouter, Depends, HTTPException, Request, status, UploadFile, File, Form
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from app.database import get_db
from app.models.user import User, Painting
from app.schemas.painting import PaintingCreate, PaintingUpdate, PaintingResponse
from app.dependencies import get_current_user, get_admin_or_support_user
from app.utils.file_handler import save_upload_file
from app.routes.achievements import check_and_unlock_achievements
from datetime import datetime, timezone, timedelta

TZ_CN = timezone(timedelta(hours=8))


def now_cn():
    return datetime.now(TZ_CN).replace(tzinfo=None)


router = APIRouter(prefix="/api/paintings", tags=["涂装作品"])

# 浏览量防刷：记录已访问的 IP（painting_id -> set of IPs）
_viewed_ips: dict[int, set] = {}


@router.post("/", response_model=PaintingResponse, summary="创建涂装作品")
def create_painting(
    painting_data: PaintingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_painting = Painting(**painting_data.dict(), owner_id=current_user.id)
    db.add(new_painting)
    db.commit()
    db.refresh(new_painting)
    return new_painting


@router.post("/upload", response_model=PaintingResponse, summary="创建作品（含图片）")
async def create_painting_with_image(
    image: UploadFile = File(...),
    title: str = Form(...),
    category: str = Form("其他"),
    description: str = Form(""),
    tags: str = Form(""),
    is_public: bool = Form(True),
    netdisk_url: str = Form(""),
    netdisk_key: str = Form(""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建作品并上传图片"""
    try:
        image_url = await save_upload_file(image)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    new_painting = Painting(
        title=title,
        category=category,
        description=description,
        image_url=image_url,
        tags=tags,
        is_public=is_public,
        netdisk_url=netdisk_url,
        netdisk_key=netdisk_key,
        owner_id=current_user.id,
        status="pending"
    )

    db.add(new_painting)
    db.commit()
    db.refresh(new_painting)

    return new_painting


@router.get("/", response_model=List[PaintingResponse], summary="获取作品列表")
def get_paintings(
    skip: int = 0,
    limit: int = 10,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Painting).filter(
        Painting.is_public == True,
        Painting.status == "active"
    ).options(joinedload(Painting.owner))

    if category:
        query = query.filter(Painting.category == category)

    return query.offset(skip).limit(limit).all()


@router.get("/my", response_model=List[PaintingResponse], summary="获取我的作品")
def get_my_paintings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(Painting).filter(
        Painting.owner_id == current_user.id
    ).options(joinedload(Painting.owner)).all()


@router.get("/{painting_id}", response_model=PaintingResponse, summary="获取作品详情")
def get_painting(
    painting_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    painting = db.query(Painting).options(
        joinedload(Painting.owner)
    ).filter(
        Painting.id == painting_id
    ).first()

    if not painting:
        raise HTTPException(status_code=404, detail="作品不存在")

    # 浏览量防刷：基于 IP 去重，同一 IP 对同一作品只计一次
    client_ip = request.client.host

    if painting_id not in _viewed_ips:
        _viewed_ips[painting_id] = set()

    if client_ip not in _viewed_ips[painting_id]:
        _viewed_ips[painting_id].add(client_ip)
        painting.view_count += 1
        db.commit()

    return painting


@router.put("/{painting_id}", response_model=PaintingResponse, summary="更新作品信息")
def update_painting(
    painting_id: int,
    painting_data: PaintingUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    painting = db.query(Painting).filter(Painting.id == painting_id).first()

    if not painting:
        raise HTTPException(status_code=404, detail="作品不存在")

    if painting.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权修改此作品")

    for key, value in painting_data.dict(exclude_unset=True).items():
        setattr(painting, key, value)

    painting.updated_at = now_cn()
    db.commit()

    return painting


@router.put("/{painting_id}/upload", response_model=PaintingResponse, summary="更新作品（含图片）")
async def update_painting_with_image(
    painting_id: int,
    image: UploadFile = File(...),
    title: str = Form(...),
    category: str = Form("其他"),
    description: str = Form(""),
    tags: str = Form(""),
    is_public: bool = Form(True),
    netdisk_url: str = Form(""),
    netdisk_key: str = Form(""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新作品并上传新图片"""
    painting = db.query(Painting).filter(Painting.id == painting_id).first()

    if not painting:
        raise HTTPException(status_code=404, detail="作品不存在")

    if painting.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权修改此作品")

    try:
        image_url = await save_upload_file(image)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    painting.title = title
    painting.category = category
    painting.description = description
    painting.image_url = image_url
    painting.tags = tags
    painting.is_public = is_public
    painting.netdisk_url = netdisk_url
    painting.netdisk_key = netdisk_key
    painting.updated_at = now_cn()

    db.commit()
    db.refresh(painting)

    return painting


@router.delete("/{painting_id}", summary="删除作品")
def delete_painting(
    painting_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    painting = db.query(Painting).filter(Painting.id == painting_id).first()

    if not painting:
        raise HTTPException(status_code=404, detail="作品不存在")

    if painting.owner_id != current_user.id and current_user.role not in ["admin", "support"]:
        raise HTTPException(status_code=403, detail="无权删除此作品")

    db.delete(painting)
    db.commit()

    # 清理防刷记录
    _viewed_ips.pop(painting_id, None)

    return {"message": "删除成功"}


# ========== 审核管理接口（管理员/客服） ==========

@router.get("/review/list", response_model=List[PaintingResponse], summary="获取待审核作品列表")
def get_pending_paintings(
    status: Optional[str] = "pending",
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_admin_or_support_user),
    db: Session = Depends(get_db)
):
    """获取指定状态的作品列表，用于审核管理"""
    query = db.query(Painting).options(joinedload(Painting.owner))

    if status:
        query = query.filter(Painting.status == status)

    return query.order_by(Painting.created_at.desc()).offset(skip).limit(limit).all()


@router.patch("/{painting_id}/status", summary="审核作品（修改状态）")
def review_painting(
    painting_id: int,
    status: str = Form(...),
    reason: str = Form(""),
    current_user: User = Depends(get_admin_or_support_user),
    db: Session = Depends(get_db)
):
    """审核作品：将状态修改为 active 或 banned"""
    if status not in ["active", "banned", "pending"]:
        raise HTTPException(status_code=400, detail="无效的状态值")

    painting = db.query(Painting).filter(Painting.id == painting_id).first()

    if not painting:
        raise HTTPException(status_code=404, detail="作品不存在")

    old_status = painting.status

    painting.status = status
    painting.updated_at = now_cn()

    db.commit()
    db.refresh(painting)

    # 作品首次审核通过后，检查作者的发布次数成就
    if old_status != "active" and status == "active":
        check_and_unlock_achievements(painting.owner_id, db)

    return {
        "message": f"作品已{ '通过审核' if status == 'active' else '被封禁' if status == 'banned' else '设为待审核' }",
        "painting": painting
    }