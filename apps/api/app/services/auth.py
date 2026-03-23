"""
认证服务层

包含注册、登录、刷新 token、登出的核心业务逻辑。

学习要点：
1. 服务层只包含业务逻辑，不处理 HTTP 请求/响应
2. 服务层通过依赖注入获取数据库会话
3. 将数据库操作与业务逻辑解耦，方便单元测试

架构：
  路由层 (auth.py) → 服务层 (这里) → 数据库层 (SQLAlchemy)
  路由层处理 HTTP    服务层处理业务    数据库层处理 SQL
"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, UnauthorizedException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
    verify_refresh_token,
)
from app.models.user import User
from app.schemas.auth import RegisterRequest


async def register_user(
    data: RegisterRequest,
    db: AsyncSession,
) -> tuple[User, str, str]:
    """
    用户注册

    流程：
    1. 检查邮箱是否已存在
    2. 哈希密码
    3. 创建用户记录
    4. 生成 JWT token 对

    参数：
        data: 注册请求数据（邮箱、密码、名称）
        db: 数据库会话

    返回：
        (用户对象, access_token, refresh_token) 三元组
    """
    # 步骤1：检查邮箱是否已被注册
    existing = await db.execute(
        select(User).where(User.email == data.email)
    )
    if existing.scalar_one_or_none() is not None:
        raise ConflictException(detail="该邮箱已被注册")

    # 步骤2：创建新用户（密码哈希后存储）
    user = User(
        email=data.email,
        password_hash=hash_password(data.password),
        name=data.name,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)  # 刷新以获取数据库生成的字段（id, created_at 等）

    # 步骤3：生成 token 对
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    return user, access_token, refresh_token


async def login_user(
    email: str,
    password: str,
    db: AsyncSession,
) -> tuple[User, str, str]:
    """
    用户登录

    流程：
    1. 通过邮箱查找用户
    2. 验证密码
    3. 生成 JWT token 对

    安全要点：
    - 无论是邮箱不存在还是密码错误，都返回相同的错误信息
    - 避免攻击者通过不同的错误信息判断邮箱是否存在
    """
    # 步骤1：查找用户
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    # 步骤2：验证密码（统一错误信息，防止信息泄露）
    if user is None or not verify_password(password, user.password_hash):
        raise UnauthorizedException(detail="邮箱或密码错误")

    # 步骤3：生成 token 对
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    return user, access_token, refresh_token


async def refresh_tokens(
    refresh_token_str: str,
    db: AsyncSession,
) -> tuple[str, str]:
    """
    刷新 Token

    流程：
    1. 验证 refresh token 的有效性
    2. 从 token 中提取用户 ID
    3. 确认用户仍然存在
    4. 签发新的 token 对（Token 轮转）

    Token 轮转（Rotation）：
    - 每次刷新都生成全新的 access + refresh token
    - 旧的 refresh token 自动失效（因为过期时间不变）
    - 好处：如果 refresh token 被盗，攻击窗口更小
    """
    # 步骤1：验证 refresh token
    payload = verify_refresh_token(refresh_token_str)
    if payload is None:
        raise UnauthorizedException(detail="无效的刷新令牌，请重新登录")

    # 步骤2：提取用户 ID
    user_id_str = payload.get("sub")
    if user_id_str is None:
        raise UnauthorizedException(detail="无效的刷新令牌")

    try:
        user_id = uuid.UUID(user_id_str)
    except ValueError:
        raise UnauthorizedException(detail="无效的刷新令牌")

    # 步骤3：确认用户存在
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise UnauthorizedException(detail="用户不存在")

    # 步骤4：签发新的 token 对
    new_access_token = create_access_token(user.id)
    new_refresh_token = create_refresh_token(user.id)

    return new_access_token, new_refresh_token


async def logout_user(token_payload: dict) -> None:
    """
    用户登出

    将当前 token 的 JTI（JWT ID）加入 Redis 黑名单。
    之后该 token 即使未过期也无法通过认证检查。

    学习要点：
    1. JTI 是每个 JWT 的唯一标识（签发时生成的 UUID）
    2. 将 JTI 存入 Redis 作为黑名单，key 格式：blacklist:{jti}
    3. TTL 设置为 token 的剩余有效期，过期后自动删除（节省内存）
    4. 认证守卫（deps.py）每次请求时检查 JTI 是否在黑名单中

    流程图：
      登出请求 → 从 token 提取 JTI → 计算剩余有效期
                                       → Redis SETEX blacklist:{jti} TTL "1"
      后续请求 → 提取 JTI → Redis EXISTS blacklist:{jti} → 存在则拒绝

    参数：
        token_payload: 已验证的 JWT token 载荷（包含 jti, exp 等字段）
    """
    import time

    from app.core.redis import redis_client

    jti = token_payload.get("jti")
    exp = token_payload.get("exp")

    if jti and exp:
        # 计算 token 的剩余有效期（秒）
        # 用 token 的过期时间减去当前时间
        remaining = int(exp) - int(time.time())

        if remaining > 0:
            try:
                # 将 JTI 加入黑名单，TTL = 剩余有效期
                # token 过期后黑名单记录自动清除，无需手动清理
                await redis_client.setex(
                    f"blacklist:{jti}",
                    remaining,
                    "1",  # 值不重要，只需要 key 存在即可
                )
            except Exception:
                # Redis 不可用时静默失败
                # 最坏情况：token 在剩余有效期内仍可使用
                pass
