# 文件处理
import os
import uuid
from fastapi import UploadFile
from pathlib import Path

# 当前文件位置：backend/app/utils/file_handler.py
CURRENT_FILE = Path(__file__).resolve()

# backend/app/utils
UTILS_DIR = CURRENT_FILE.parent

# backend/app
APP_DIR = UTILS_DIR.parent

# 固定上传目录：backend/app/uploads
UPLOAD_DIR = APP_DIR / "uploads"

# 头像上传目录：backend/app/uploads/avatars
AVATAR_UPLOAD_DIR = UPLOAD_DIR / "avatars"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
AVATAR_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
ALLOWED_EXTENSIONS = ALLOWED_IMAGE_EXTENSIONS | ALLOWED_VIDEO_EXTENSIONS


async def save_upload_file(file: UploadFile) -> str:
    """保存上传文件（图片或视频）"""
    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise ValueError(f"不支持的文件格式: {file_extension}")

    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = UPLOAD_DIR / unique_filename

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    return f"/uploads/{unique_filename}"


async def save_image_file(file: UploadFile) -> str:
    """保存图片文件"""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise ValueError("只允许上传图片文件")

    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError(f"不支持的图片格式: {file_extension}")

    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = UPLOAD_DIR / unique_filename

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    return f"/uploads/{unique_filename}"


async def save_video_file(file: UploadFile) -> str:
    """保存视频文件"""
    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in ALLOWED_VIDEO_EXTENSIONS:
        raise ValueError(
            f"不支持的视频格式: {file_extension}，请上传 MP4、MOV、AVI、MKV 或 WEBM 格式"
        )

    # 限制视频大小 500MB
    content = await file.read()
    max_size = 500 * 1024 * 1024

    if len(content) > max_size:
        raise ValueError("视频文件大小不能超过 500MB")

    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = UPLOAD_DIR / unique_filename

    with open(file_path, "wb") as f:
        f.write(content)

    return f"/uploads/{unique_filename}"


async def save_avatar_file(file: UploadFile) -> str:
    """保存头像文件"""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise ValueError("只允许上传图片文件")

    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError(f"不支持的图片格式: {file_extension}")

    unique_filename = f"{uuid.uuid4().hex}{file_extension}"
    file_path = AVATAR_UPLOAD_DIR / unique_filename

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    return f"/uploads/avatars/{unique_filename}"