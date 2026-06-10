# 使用 Python 脚本设置客服角色

from app.database import SessionLocal
from app.models.user import User
db = SessionLocal()
user = db.query(User).filter(User.username == '炒鸡管理员').first()
user.role = 'admin'; db.commit(); print('✅ 已设置为管理员')
