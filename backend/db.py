from pathlib import Path
import sqlite3

# 固定使用项目根目录下的 todos.db，避免从不同目录启动时生成多个数据库文件。
DATABASE = Path(__file__).resolve().parent.parent / "todos.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)

    # 让查询结果可以像字典一样通过 row["task"] 读取字段。
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # 如果表不存在就创建；如果已存在，不会覆盖已有数据。
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            done BOOLEAN NOT NULL
        )
    """)

    # 数据库为空时插入两条示例任务，方便第一次运行就能看到列表。
    cursor.execute("SELECT COUNT(*) FROM todos")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO todos (task, done) VALUES (?, ?)",
            [
                ("学习Python基础语法", False),
                ("理解 Flask 框架", False),
            ],
        )
    conn.commit()
    conn.close()
