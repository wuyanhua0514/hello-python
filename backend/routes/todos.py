from flask import Blueprint, jsonify, request

from backend.routes.auth import login_required
from backend.services.todo_service import (
    create_todo,
    delete_todo,
    list_todos,
    update_todo,
)

todos_bp = Blueprint("todos", __name__, url_prefix="/api")


@todos_bp.route("/todos", methods=["GET", "POST"])
@login_required
def todos():
    if request.method == "POST":
        data = request.get_json() or {}
        task = data.get("task", "").strip()
        done = bool(data.get("done", False))

        if not task:
            return jsonify({"error": "task 不能为空"}), 400

        return jsonify(create_todo(task, done)), 201

    return jsonify(list_todos())


@todos_bp.route("/todos/<int:todo_id>", methods=["PUT"])
@login_required
def update_todo_route(todo_id):
    data = request.get_json() or {}
    task = data.get("task", "").strip()
    done = bool(data.get("done", False))

    if not task:
        return jsonify({"error": "task 不能为空"}), 400

    todo = update_todo(todo_id, task, done)
    if todo is None:
        return jsonify({"error": "待办事项不存在"}), 404

    return jsonify(todo)


@todos_bp.route("/todos/<int:todo_id>", methods=["DELETE"])
@login_required
def delete_todo_route(todo_id):
    if not delete_todo(todo_id):
        return jsonify({"error": "待办事项不存在"}), 404

    return jsonify({"message": "删除成功"})
