"""
安全工具模块：密码哈希 + JWT Token

学习要点：
1. 密码永远不能明文存储，必须使用 bcrypt 等算法哈希后存储
2. JWT (JSON Web Token) 是一种无状态认证方案：
   - Header: 签名算法
   - Payload: 用户信息 + 过期时间
   - Signature: 用密钥签名，防止篡改
3. Access Token (短期) + Refresh Token (长期) 双 token 机制：
   - Access Token: 15分钟，用于 API 请求认证
   - Refresh Token: 7天，用于刷新 Access Token
   - 好处：即使 Access Token 泄露，影响时间有限

JWT Token 结构：
  xxxxx.yyyyy.zzzzz
  │      │      └── 签名（用密钥加密，保证不被篡改）
  │      └── 载荷（用户信息，Base64 编码，非加密！）
  └── 头部（算法信息）
"""

import uuid
from datetime import UTC, datetime, timedelta

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import get_settings

# 获取配置
settings = get_settings()

# ============================
# 密码哈希工具
# ============================
# CryptContext 是 passlib 的密码上下文管理器
# schemes=["bcrypt"] 指定使用 bcrypt 算法
# bcrypt 特点：
#   - 自带盐值（salt），不需要手动管理
#   - 可调节计算强度（rounds 参数）
#   - 单向不可逆：只能验证，无法解密
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    将明文密码哈希为安全的字符串

    示例：
    hash_password("mypassword123")
    → "$2b$12$LJ3m4ynKbN5n5e5r5e5r5eOx..."（每次结果不同，因为盐值随机）
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证明文密码是否匹配哈希值

    示例：
    verify_password("mypassword123", "$2b$12$LJ3m4ynKbN5n...")
    → True 或 False
    """
    return pwd_context.verify(plain_password, hashed_password)


# ============================
# JWT Token 工具
# ============================

def create_access_token(user_id: uuid.UUID) -> str:
    """
    创建 Access Token（短期令牌）

    参数：
        user_id: 用户 UUID，存入 token 的 "sub"（subject）字段

    返回：
        JWT 字符串

    Token 载荷内容：
    {
        "sub": "550e8400-e29b-41d4-a716-446655440000",  # 用户 ID
        "jti": "unique-token-id",                        # Token 唯一标识（用于黑名单）
        "type": "access",                                # Token 类型
        "exp": 1700000000,                               # 过期时间戳
        "iat": 1699999100                                # 签发时间戳
    }
    """
    now = datetime.now(UTC)
    expire = now + timedelta(minutes=settings.access_token_expire_minutes)

    payload = {
        "sub": str(user_id),           # subject: 用户 ID
        "jti": str(uuid.uuid4()),      # JWT ID: 唯一标识，用于登出时加入黑名单
        "type": "access",              # 区分 access 和 refresh token
        "exp": expire,                 # 过期时间
        "iat": now,                    # 签发时间
    }

    # 用密钥签名生成 JWT 字符串
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def create_refresh_token(user_id: uuid.UUID) -> str:
    """
    创建 Refresh Token（长期令牌）

    与 Access Token 类似，但有效期更长（7天）。
    用于在 Access Token 过期后，无需重新登录即可获取新的 Access Token。
    """
    now = datetime.now(UTC)
    expire = now + timedelta(days=settings.refresh_token_expire_days)

    payload = {
        "sub": str(user_id),
        "jti": str(uuid.uuid4()),
        "type": "refresh",
        "exp": expire,
        "iat": now,
    }

    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def verify_access_token(token: str) -> dict | None:
    """
    验证 Access Token 的有效性

    验证内容：
    1. 签名是否正确（防止伪造）
    2. 是否已过期
    3. 类型是否为 "access"

    返回：
        验证通过返回 payload 字典，失败返回 None
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
        # 检查 token 类型
        if payload.get("type") != "access":
            return None
        return payload
    except JWTError:
        # JWTError 包含：过期、签名错误、格式错误等所有 JWT 异常
        return None


def verify_refresh_token(token: str) -> dict | None:
    """
    验证 Refresh Token 的有效性

    与 verify_access_token 类似，但检查类型为 "refresh"
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
        if payload.get("type") != "refresh":
            return None
        return payload
    except JWTError:
        return None
