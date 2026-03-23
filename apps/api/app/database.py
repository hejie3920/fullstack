"""
数据库连接和会话管理模块

这是整个后端与 PostgreSQL 交互的基础设施层。

学习要点：
1. SQLAlchemy 2.0 使用 create_async_engine 创建异步引擎
2. async_sessionmaker 创建异步会话工厂
3. DeclarativeBase 是所有 ORM 模型的基类
4. get_db 是 FastAPI 依赖注入函数，每个请求获得独立的数据库会话

架构说明：
  请求 → FastAPI 路由 → Depends(get_db) → 获取数据库会话 → 执行操作 → 自动关闭会话

连接池工作原理：
  ┌─────────────────────────────────────┐
  │          连接池 (pool_size=20)       │
  │  ┌────┐ ┌────┐ ┌────┐    ┌────┐   │
  │  │连接1│ │连接2│ │连接3│... │连接20│  │
  │  └────┘ └────┘ └────┘    └────┘   │
  │                                     │
  │  + max_overflow=10（临时额外连接）    │
  │  = 最多同时 30 个数据库连接          │
  └─────────────────────────────────────┘

  每个请求从池中借一个连接，用完归还。
  避免了每次请求都建立新连接的开销。
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import get_settings

# 获取配置
settings = get_settings()

# ============================
# 创建异步数据库引擎
# ============================
# engine 是与数据库的底层连接管理器
# 它维护着连接池，负责连接的创建、复用和回收
engine = create_async_engine(
    settings.database_url,
    # --- 连接池配置（高并发的关键） ---
    pool_size=settings.database_pool_size,           # 池中保持的连接数
    max_overflow=settings.database_max_overflow,     # 允许的额外连接数
    pool_timeout=settings.database_pool_timeout,     # 获取连接的超时时间
    pool_recycle=3600,                               # 连接最大存活时间（秒），防止连接被数据库关闭
    pool_pre_ping=True,                              # 使用前检测连接是否存活（防止使用已断开的连接）
    # --- 调试选项 ---
    echo=settings.debug,  # True 时打印所有 SQL 语句（仅开发环境使用）
)

# ============================
# 创建异步会话工厂
# ============================
# Session 是与数据库交互的高层接口
# 每个请求应该使用独立的 Session（避免数据污染）
async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # 提交后不自动过期对象属性（避免额外查询）
)


# ============================
# ORM 模型基类
# ============================
class Base(DeclarativeBase):
    """
    所有 SQLAlchemy 模型的基类

    所有数据库模型都要继承这个类，例如：
    class User(Base):
        __tablename__ = "users"
        ...

    DeclarativeBase 是 SQLAlchemy 2.0 的新写法，
    替代了旧版的 declarative_base() 函数。
    """

    pass


# ============================
# FastAPI 依赖注入函数
# ============================
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    获取数据库会话（FastAPI 依赖注入）

    这是一个异步生成器函数，用作 FastAPI 的 Depends() 依赖。

    使用方式：
        @router.get("/todos")
        async def list_todos(db: AsyncSession = Depends(get_db)):
            ...

    工作流程：
    1. 请求到达 → 从连接池获取一个 Session
    2. yield session → 路由函数使用这个 Session 执行数据库操作
    3. 请求结束 → finally 块关闭 Session，连接归还给池

    学习要点：
    - async with 确保会话正确关闭
    - yield 让 FastAPI 在请求前后执行代码（类似中间件）
    - finally 保证即使发生异常也会关闭会话
    """
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()
