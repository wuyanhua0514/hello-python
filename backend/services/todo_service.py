from backend.db import get_db_connection


def row_to_todo(row):
    return {"id": row["id"], "task": row["task"], "done": bool(row["done"])}


def list_todos():
    conn = get_db_connection()
    rows = conn.execute("SELECT id, task, done FROM todos ORDER BY id DESC").fetchall()
    conn.close()
    return [row_to_todo(row) for row in rows]


def create_todo(task, done):
    conn = get_db_connection()
    cursor = conn.execute(
        "INSERT INTO todos (task, done) VALUES (?, ?)",
        (task, done),
    )
    conn.commit()
    todo = {"id": cursor.lastrowid, "task": task, "done": done}
    conn.close()
    return todo


def update_todo(todo_id, task, done):
    conn = get_db_connection()
    cursor = conn.execute(
        "UPDATE todos SET task = ?, done = ? WHERE id = ?",
        (task, done, todo_id),
    )
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return None

    row = conn.execute(
        "SELECT id, task, done FROM todos WHERE id = ?",
        (todo_id,),
    ).fetchone()
    conn.close()
    return row_to_todo(row)


def delete_todo(todo_id):
    conn = get_db_connection()
    cursor = conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted
