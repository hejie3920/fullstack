# ============================================
# FastAPI 后端 Dockerfile（多阶段构建）
# ============================================
#
# 多阶段构建原理：
#   阶段1 (builder): 安装所有依赖（包含编译工具，镜像较大）
#   阶段2 (runner):  只复制运行所需的文件（最终镜像很小）
#
# 构建命令：
#   docker build -t enterprise-todo-api .
#
# 运行命令：
#   docker run -p 8000:8000 --env-file ../../.env enterprise-todo-api

# ============================================
# 阶段1：构建阶段 - 安装依赖
# ============================================
FROM python:3.12-slim AS builder

# 安装 uv（极快的 Python 包管理器）
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# 设置工作目录
WORKDIR /app

# 先复制依赖文件（利用 Docker 层缓存）
# 只要这两个文件没变，Docker 就会使用缓存的依赖层，大幅加速构建
COPY pyproject.toml uv.lock* ./
COPY README.md ./

# 安装生产依赖（不安装开发依赖）
RUN uv sync --frozen --no-dev

# 复制应用源码
COPY app/ ./app/
COPY alembic/ ./alembic/
COPY alembic.ini ./

# ============================================
# 阶段2：运行阶段 - 最小化镜像
# ============================================
FROM python:3.12-slim AS runner

# 安装运行时必需的系统库
# libpq5: PostgreSQL 客户端库（asyncpg 需要）
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# 创建非 root 用户（安全最佳实践）
# 容器内以最小权限运行，即使被攻破也无法执行高权限操作
RUN groupadd --gid 1000 appuser && \
    useradd --uid 1000 --gid appuser --shell /bin/bash --create-home appuser

# 设置工作目录
WORKDIR /app

# 从 builder 阶段复制虚拟环境和应用代码
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app/app /app/app
COPY --from=builder /app/alembic /app/alembic
COPY --from=builder /app/alembic.ini /app/alembic.ini

# 将虚拟环境的 bin 目录加入 PATH
ENV PATH="/app/.venv/bin:$PATH"

# 切换到非 root 用户
USER appuser

# 暴露端口（文档性质，实际端口映射在 docker run 时指定）
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/v1/health/live')" || exit 1

# 启动命令
# --host 0.0.0.0: 监听所有网络接口（容器内必须这样配置）
# --workers 4: 启动 4 个 worker 进程（生产环境）
# 开发环境可以用 --reload 替代 --workers
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
