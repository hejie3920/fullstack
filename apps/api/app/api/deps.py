"""
FastAPI 依赖注入函数

学习要点：
1. FastAPI 的 Depends() 机制是依赖注入的核心
2. 依赖函数可以嵌套：get_current_user 依赖 get_db
3. 依赖注入让代码更可测试（测试时可以替换依赖）

依赖注入链示意：
  路由函数
    └── Depends(get_current_user)    ← 获取当前登录用户
          ├── Depends(get_db)        ← 获取数据库会话
          └── 从请求头提取 JWT token ← 验证 token

使用方式：
  @router.get("/todos")
  async def list_todos(
      db: AsyncSession = Depends(get_db),            # 数据库会话
      current_user: User = Depends(get_current_user), # 当前用户
  ):
      ...
"""

import uuid
from collections.abc import AsyncGenerator

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.exceptions import UnauthorizedException
from app.core.redis import redis_client
from app.database import get_db  # noqa: F401 - 重新导出供外部使用
from app.models.user import User

# 获取配置
settings = get_settings()

# ============================
# HTTP Bearer Token 提取器
# ============================
# HTTPBearer 会自动从请求头 "Authorization: Bearer <token>" 中提取 token
# auto_error=False 表示缺少 token 时不自动报错，由我们自己处理
http_bearer = HTTPBearer(auto_error=False)


# ============================
# Redis 依赖（后续实现 Redis 连接后启用）
# ============================
async def get_redis() -> AsyncGenerator[None, None]:
    """
    获取 Redis 连接（FastAPI 依赖注入）

    TODO: 在任务 8.1 实现 Redis 连接后替换为真实实现
    """
    # 暂时返回 None，等 Redis 模块实现后替换
    yield None


# ============================
# 获取当前登录用户
# ============================
async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(http_bearer),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    获取当前登录用户（核心认证依赖）

    工作流程：
    1. 从请求头提取 Bearer token
    2. 验证 JWT token 的有效性和签名
    3. 检查 token 是否在 Redis 黑名单中（登出后的 token）
    4. 从数据库查询用户信息
    5. 返回用户对象

    学习要点：
    - 这是一个"守卫"函数，未认证的请求到不了路由函数
    - 通过 Depends() 链式调用，自动获取 db session 和 token
    """
    # 步骤1：检查是否提供了 token
    if credentials is None:
        raise UnauthorizedException(detail="未提供认证令牌")

    token = credentials.credentials

    # 步骤2：验证 JWT token
    # 导入在函数内部，避免循环导入
    from app.core.security import verify_access_token

    payload = verify_access_token(token)
    if payload is None:
        raise UnauthorizedException(detail="无效的认证令牌")

    # 步骤3：从 token 中提取用户 ID
    user_id_str = payload.get("sub")
    if user_id_str is None:
        raise UnauthorizedException(detail="无效的认证令牌")

    try:
        user_id = uuid.UUID(user_id_str)
    except ValueError:
        raise UnauthorizedException(detail="无效的认证令牌")

    # 步骤4：检查 Redis 黑名单（登出后的 token 会被加入黑名单）
    # JTI (JWT ID) 是 token 的唯一标识，登出时将 JTI 存入 Redis
    # 每次请求时检查该 JTI 是否在黑名单中
    jti = payload.get("jti")
    if jti:
        try:
            is_blacklisted = await redis_client.exists(f"blacklist:{jti}")
            if is_blacklisted:
                raise UnauthorizedException(detail="令牌已失效，请重新登录")
        except UnauthorizedException:
            raise
        except Exception:
            # Redis 不可用时不阻塞认证（降级策略）
            pass

    # 步骤5：从缓存或数据库查询用户
    # 用户信息缓存 5 分钟，减少频繁查库
    from app.services.cache import cache_get_json, cache_set_json

    cache_key = f"user:profile:{user_id}"

    # 先查缓存
    cached_user = await cache_get_json(cache_key)
    if cached_user is not None:
        # 缓存命中：从缓存数据重建用户对象
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if user is not None:
            return user

    # 缓存未命中：查询数据库
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if user is None:
        raise UnauthorizedException(detail="用户不存在")

    # 写入缓存（TTL 5 分钟 = 300 秒）
    await cache_set_json(cache_key, {
        "id": str(user.id),
        "email": user.email,
        "name": user.name,
    }, ttl=300)

    return user
