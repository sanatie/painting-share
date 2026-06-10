
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 当前文件位置：backend/app/database.py
CURRENT_FILE = Path(__file__).resolve()

# backend/app
APP_DIR = CURRENT_FILE.parent

# backend
BACKEND_DIR = APP_DIR.parent

# 固定数据库路径：backend/painting_share.db
DB_PATH = BACKEND_DIR / "painting_share.db"

SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
