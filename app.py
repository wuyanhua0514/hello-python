from functools import wraps
import sqlite3

from flask import Flask, jsonify, request, session

DATABASE = "todos.db"
USERNAME = "admin"
PASSWORD = "123456"

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-secret-key"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            done BOOLEAN NOT NULL
        )
    """)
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


init_db()


def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not session.get("user"):
            return jsonify({"error": "请先登录"}), 401
        return view_func(*args, **kwargs)

    return wrapped_view


def row_to_todo(row):
    return {"id": row["id"], "task": row["task"], "done": bool(row["done"])}


@app.route("/api/health")
def health():
    return jsonify({"message": "Flask API is running"})


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if username != USERNAME or password != PASSWORD:
        return jsonify({"error": "用户名或密码错误"}), 401

    session["user"] = {"username": username}
    return jsonify({"username": username})


@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "退出成功"})


@app.route("/api/me")
def me():
    user = session.get("user")
    if not user:
        return jsonify({"error": "未登录"}), 401
    return jsonify(user)


@app.route("/api/todos", methods=["GET", "POST"])
@login_required
def get_todos():
    if request.method == "POST":
        data = request.get_json() or {}
        task = data.get("task", "").strip()
        done = bool(data.get("done", False))

        if not task:
            return jsonify({"error": "task 不能为空"}), 400

        conn = get_db_connection()
        cursor = conn.execute(
            "INSERT INTO todos (task, done) VALUES (?, ?)",
            (task, done),
        )
        conn.commit()
        new_todo = {"id": cursor.lastrowid, "task": task, "done": done}
        conn.close()
        return jsonify(new_todo), 201

    conn = get_db_connection()
    rows = conn.execute("SELECT id, task, done FROM todos ORDER BY id DESC").fetchall()
    conn.close()
    todos = [row_to_todo(row) for row in rows]
    return jsonify(todos)


@app.route("/api/todos/<int:todo_id>", methods=["PUT"])
@login_required
def update_todo(todo_id):
    data = request.get_json() or {}
    task = data.get("task", "").strip()
    done = bool(data.get("done", False))

    if not task:
        return jsonify({"error": "task 不能为空"}), 400

    conn = get_db_connection()
    cursor = conn.execute(
        "UPDATE todos SET task = ?, done = ? WHERE id = ?",
        (task, done, todo_id),
    )
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "待办事项不存在"}), 404

    row = conn.execute(
        "SELECT id, task, done FROM todos WHERE id = ?",
        (todo_id,),
    ).fetchone()
    conn.close()
    return jsonify(row_to_todo(row))


@app.route("/api/todos/<int:todo_id>", methods=["DELETE"])
@login_required
def delete_todo(todo_id):
    conn = get_db_connection()
    cursor = conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "待办事项不存在"}), 404

    return jsonify({"message": "删除成功"})


if __name__ == '__main__':
    app.run(debug=True)