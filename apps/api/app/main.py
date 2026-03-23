"""
FastAPI 应用入口

这是整个后端的启动文件。

学习要点：
1. lifespan 管理应用的生命周期（启动/关闭时的资源初始化和清理）
2. CORS 中间件解决前端跨域问题
3. include_router 注册路由模块（类似 Express 的 app.use()）
4. Swagger UI 自动生成 API 文档（访问 /docs）

启动命令：
  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings

# 获取配置
settings = get_settings()


# ============================
# 应用生命周期管理
# ============================
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    应用生命周期管理器

    学习要点：
    - @asynccontextmanager 将异步生成器转换为上下文管理器
    - yield 之前的代码在应用启动时执行（初始化资源）
    - yield 之后的代码在应用关闭时执行（清理资源）

    这里初始化：
    1. 数据库连接池
    2. Redis 连接
    3. 其他需要预加载的资源
    """
    # --- 启动时执行 ---
    # 初始化结构化日志系统（必须在其他模块使用日志之前）
    from app.core.logging import setup_logging, get_logger
    setup_logging()
    log = get_logger("app.startup")

    log.info(
        "🚀 应用启动中...",
        database=f"{settings.database_host}:{settings.database_port}/{settings.database_name}",
        redis=f"{settings.redis_host}:{settings.redis_port}",
        debug=settings.debug,
    )

    yield  # 应用运行中...

    # --- 关闭时执行 ---
    log.info("🛑 应用关闭中，正在清理资源...")
    # 关闭数据库连接池
    from app.database import engine
    await engine.dispose()
    log.info("✓ 数据库连接池已关闭")
    # 关闭 Redis 连接池
    from app.core.redis import close_redis
    await close_redis()
    log.info("✓ Redis 连接池已关闭")


# ============================
# 创建 FastAPI 应用实例
# ============================
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="企业级 TodoList API - 基于 FastAPI + SQLAlchemy + Redis",
    # API 文档配置
    docs_url="/docs",           # Swagger UI 地址
    redoc_url="/redoc",         # ReDoc 地址
    openapi_url="/openapi.json",  # OpenAPI schema 地址
    # 生命周期管理器
    lifespan=lifespan,
)


# ============================
# CORS 跨域中间件
# ============================
# 浏览器的同源策略会阻止前端(localhost:3000)访问后端(localhost:8000)
# CORS 中间件告诉浏览器："允许这些域名访问我的 API"
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,  # 允许的前端域名
    allow_credentials=True,                     # 允许携带 Cookie（Refresh Token 需要）
    allow_methods=["*"],                        # 允许所有 HTTP 方法
    allow_headers=["*"],                        # 允许所有请求头
)


# ============================
# 注册全局异常处理器
# ============================
from app.core.exceptions import register_exception_handlers
register_exception_handlers(app)


# ============================
# 注册中间件（注意：注册顺序与执行顺序相反）
# ============================
# 中间件执行顺序：请求 → 日志中间件 → 限流中间件 → 路由 → 限流中间件 → 日志中间件 → 响应
# 注册顺序与执行顺序相反：最后注册的最先执行
from app.core.middleware import RateLimitMiddleware, RequestLoggingMiddleware
app.add_middleware(RateLimitMiddleware)         # 第二个执行：限流检查
app.add_middleware(RequestLoggingMiddleware)     # 第一个执行：记录日志和 request_id


# ============================
# 注册路由
# ============================
# 每个路由模块对应一组相关的 API 端点
from app.api.v1 import auth, health, tags, todos, users
app.include_router(auth.router, prefix=settings.api_prefix)    # /api/v1/auth/*
app.include_router(users.router, prefix=settings.api_prefix)   # /api/v1/users/*
app.include_router(todos.router, prefix=settings.api_prefix)   # /api/v1/todos/*
app.include_router(tags.router, prefix=settings.api_prefix)    # /api/v1/tags/*
app.include_router(health.router, prefix=settings.api_prefix)  # /api/v1/health/*

# WebSocket 路由（无前缀，直接挂载到根路径）
from app.websocket.todos import router as ws_router
app.include_router(ws_router)                                    # /ws/todos


# ============================
# 注册 Prometheus 指标采集
# ============================
from app.core.metrics import setup_metrics
setup_metrics(app)


# ============================
# 根路径（健康检查 / 欢迎信息）
# ============================
@app.get("/", tags=["根路径"])
async def root():
    """API 根路径，返回基本信息"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": f"{settings.api_prefix}/health/live",
    }
