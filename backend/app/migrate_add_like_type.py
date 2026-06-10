# 新建文件: C:\Py的秘密\网站ai开发\painting-share\backend\app\migrate_add_like_type.py

"""
数据库迁移脚本：为 likes 表添加 like_type 字段
"""
import sqlite3
import os

# 数据库文件路径
DB_PATH = os.path.join(os.path.dirname(__file__), "painting_share.db")

print(f"数据库路径: {DB_PATH}")
print(f"文件是否存在: {os.path.exists(DB_PATH)}")


def migrate():
    if not os.path.exists(DB_PATH):
        print(f"数据库文件不存在: {DB_PATH}")
        print("请先启动后端服务创建数据库")
        return

    print("开始连接数据库...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        # 检查 like_type 列是否已存在
        cursor.execute("PRAGMA table_info(likes)")
        columns = [column[1] for column in cursor.fetchall()]
        print(f"当前 likes 表的列: {columns}")

        if "like_type" in columns:
            print("✓ like_type 字段已存在，无需迁移")
        else:
            print("正在添加 like_type 字段...")
            cursor.execute("ALTER TABLE likes ADD COLUMN like_type VARCHAR(20) DEFAULT 'normal'")
            conn.commit()
            print("✓ 成功添加 like_type 字段")

            # 更新现有记录的 like_type 为 'normal'
            cursor.execute("UPDATE likes SET like_type = 'normal' WHERE like_type IS NULL")
            conn.commit()
            print("✓ 已更新现有记录")

    except Exception as e:
        print(f"✗ 迁移失败: {e}")
        conn.rollback()
    finally:
        conn.close()
        print("数据库连接已关闭")


if __name__ == "__main__":
    print("=" * 50)
    print("开始执行数据库迁移")
    print("=" * 50)
    migrate()
    print("=" * 50)
    print("迁移完成")
    print("=" * 50)

