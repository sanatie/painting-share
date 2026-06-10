# migrate_add_support_role.py
from app.database import engine
from sqlalchemy import text


def migrate():
    """添加角色字段和发送者ID字段"""
    with engine.connect() as conn:
        # 检查字段是否已存在
        result = conn.execute(text("PRAGMA table_info(users)"))
        columns = [row[1] for row in result.fetchall()]

        if 'role' not in columns:
            print("添加 role 字段到 users 表...")
            conn.execute(text("ALTER TABLE users ADD COLUMN role VARCHAR(20) DEFAULT 'user'"))
            conn.commit()
            print("✅ role 字段添加成功")
        else:
            print("⚠️ role 字段已存在")

        # 检查 support_messages 表的 sender_id 字段
        result = conn.execute(text("PRAGMA table_info(support_messages)"))
        columns = [row[1] for row in result.fetchall()]

        if 'sender_id' not in columns:
            print("添加 sender_id 字段到 support_messages 表...")
            conn.execute(text("ALTER TABLE support_messages ADD COLUMN sender_id INTEGER"))
            conn.commit()
            print("✅ sender_id 字段添加成功")
        else:
            print("⚠️ sender_id 字段已存在")

        print("\n🎉 迁移完成！")


if __name__ == "__main__":
    migrate()
