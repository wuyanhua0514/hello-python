from flask import Flask, jsonify, render_template, request
import sqlite3


DATABASE = "todos.db"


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

app = Flask(__name__)


@app.route("/")
@app.route("/about")
def index():
    return render_template("index.html")


@app.route("/api/todos", methods=["GET", "POST"])
def get_todos():
    if request.method == "POST":
        data = request.get_json()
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
    rows = conn.execute("SELECT id, task, done FROM todos").fetchall()
    conn.close()
    todos = [
        {"id": row["id"], "task": row["task"], "done": bool(row["done"])}
        for row in rows
    ]
    return jsonify(todos)


@app.route("/api/todos/<int:todo_id>", methods=["DELETE"])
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