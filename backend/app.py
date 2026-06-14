from flask import Flask, jsonify

from backend.db import init_db
from backend.routes.auth import auth_bp
from backend.routes.todos import todos_bp


def create_app():
    # 使用工厂函数创建 Flask 应用，后续测试或多环境配置会更方便。
    app = Flask(__name__)

    # session 登录状态需要 SECRET_KEY 加密签名；生产环境应改成环境变量。
    app.config["SECRET_KEY"] = "dev-secret-key"

    # 应用启动时确保数据库和基础表已经存在。
    init_db()

    # 蓝图把不同业务模块的路由拆开管理，避免所有接口都堆在 app.py。
    app.register_blueprint(auth_bp)
    app.register_blueprint(todos_bp)

    @app.route("/api/health")
    def health():
        # 健康检查接口，用来确认后端服务是否正常运行。
        return jsonify({"message": "Flask API is running"})

    return app


# 给 python3 app.py 和部分部署工具直接使用。
app = create_app()
