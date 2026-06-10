from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserUpdate, Token, PasswordChange
from app.utils.password import hash_password, verify_password
from app.utils.auth import create_access_token, verify_token, ACCESS_TOKEN_EXPIRE_MINUTES
from app.dependencies import get_current_user
from datetime import timedelta
import uuid
import os

router = APIRouter(prefix="/api/users", tags=["用户管理"])

ALLOWED_AVATAR_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
MAX_AVATAR_SIZE = 2 * 1024 * 1024  # 2MB
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/users/login")


@router.post("/register", summary="用户注册")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="用户名或邮箱已存在")

    hashed_pwd = hash_password(user_data.password)
    new_user = User(username=user_data.username, email=user_data.email, hashed_password=hashed_pwd)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {
        "id": new_user.id,
        "username": new_user.username,
        "email": new_user.email,
        "avatar_url": new_user.avatar_url,
        "bio": new_user.bio or "",
        "role": new_user.role,
        "created_at": str(new_user.created_at),
        "is_active": new_user.is_active
    }


@router.post("/login", response_model=Token, summary="用户登录")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """登录接口 - 使用 OAuth2PasswordRequestForm"""
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    if not user.is_active:
        raise HTTPException(status_code=400, detail="用户已被禁用")

    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", summary="获取当前用户信息")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "avatar_url": current_user.avatar_url,
        "bio": current_user.bio or "",
        "role": current_user.role,
        "created_at": str(current_user.created_at),
        "is_active": current_user.is_active
    }


@router.get("/{user_id}", summary="获取指定用户信息")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "avatar_url": user.avatar_url,
        "bio": user.bio or "",
        "role": user.role,
        "created_at": str(user.created_at),
        "is_active": user.is_active
    }


@router.put("/me", summary="更新当前用户信息")
def update_me(update_data: UserUpdate, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="无效的认证凭证")
    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="无效的认证凭证")

    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    for key, value in update_data.dict(exclude_unset=True).items():
        setattr(user, key, value)
    db.commit()
    db.refresh(user)
    return user


@router.post("/avatar", summary="上传用户头像")
async def upload_avatar(
    file: UploadFile = File(...),
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """上传头像"""
    # 手动验证 token 并查询用户（使用同一个 db session）
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="无效的认证凭证")
    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="无效的认证凭证")

    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 验证文件扩展名
    ext = os.path.splitext(file.filename)[1].lower() if file.filename else ""
    if ext not in ALLOWED_AVATAR_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件格式，仅支持：{', '.join(ALLOWED_AVATAR_EXTENSIONS)}"
        )

    # 验证文件大小
    content = await file.read()
    if len(content) > MAX_AVATAR_SIZE:
        raise HTTPException(status_code=400, detail="头像文件大小不能超过 2MB")

    # 创建 avatars 目录
    avatar_dir = os.path.join("uploads", "avatars")
    os.makedirs(avatar_dir, exist_ok=True)

    # 生成唯一文件名
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(avatar_dir, filename)

    # 保存文件
    with open(filepath, "wb") as f:
        f.write(content)

    # 更新用户头像 URL（user 和 db 在同一 session 中）
    user.avatar_url = f"/uploads/avatars/{filename}"
    db.commit()

    return {"avatar_url": user.avatar_url}

@router.put("/password", summary="修改密码")
def change_password(
    data: PasswordChange,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="无效的认证凭证")
    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="无效的认证凭证")

    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    if not verify_password(data.old_password, user.hashed_password):
        raise HTTPException(status_code=400, detail="旧密码错误")

    user.hashed_password = hash_password(data.new_password)
    db.commit()
    return {"message": "密码修改成功"}