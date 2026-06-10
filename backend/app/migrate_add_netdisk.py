import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "painting_share.db")


def migrate():
    if not os.path.exists(DB_PATH):
        print(f"数据库文件不存在: {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("PRAGMA table_info(paintings)")
        columns = [column[1] for column in cursor.fetchall()]

        if "netdisk_url" not in columns:
            cursor.execute("ALTER TABLE paintings ADD COLUMN netdisk_url VARCHAR(500) DEFAULT ''")
            print("✅ 已添加 netdisk_url 字段")
        else:
            print("ℹ️ netdisk_url 字段已存在")

        if "netdisk_key" not in columns:
            cursor.execute("ALTER TABLE paintings ADD COLUMN netdisk_key VARCHAR(200) DEFAULT ''")
            print("✅ 已添加 netdisk_key 字段")
        else:
            print("ℹ️ netdisk_key 字段已存在")

        conn.commit()
        print("🎉 迁移完成！")
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        conn.rollback()
    finally:
        conn.close()


if __name__ == "__main__":
    migrate()
