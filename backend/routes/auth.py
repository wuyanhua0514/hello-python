from functools import wraps

from flask import Blueprint, jsonify, request, session

USERNAME = "admin"
PASSWORD = "123456"

auth_bp = Blueprint("auth", __name__, url_prefix="/api")


def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not session.get("user"):
            return jsonify({"error": "请先登录"}), 401
        return view_func(*args, **kwargs)

    return wrapped_view


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if username != USERNAME or password != PASSWORD:
        return jsonify({"error": "用户名或密码错误"}), 401

    session["user"] = {"username": username}
    return jsonify({"username": username})


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "退出成功"})


@auth_bp.route("/me")
def me():
    user = session.get("user")
    if not user:
        return jsonify({"error": "未登录"}), 401
    return jsonify(user)
