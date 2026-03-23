"""
认证路由模块

提供用户注册、登录、刷新 Token、登出的 API 端点。

学习要点：
1. APIRouter 将相关路由分组（类似 Express 的 Router）
2. response_model 指定响应类型，FastAPI 自动序列化和过滤字段
3. status_code 设置成功响应的 HTTP 状态码
4. Cookie 操作：通过 Response 对象设置/删除 httpOnly cookie

端点列表：
  POST /register  → 注册新用户
  POST /login     → 用户登录
  POST /refresh   → 刷新 Token
  POST /logout    → 用户登出
"""

from fastapi import APIRouter, Cookie, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.exceptions import UnauthorizedException
from app.core.security import verify_access_token
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    TokenResponse,
)
from app.schemas.user import UserResponse
from app.services.auth import login_user, logout_user, refresh_tokens, register_user

# 创建路由分组，所有端点都在 /auth 前缀下
router = APIRouter(prefix="/auth", tags=["认证"])


# ============================
# Refresh Token Cookie 配置
# ============================
# Cookie 配置常量
REFRESH_TOKEN_COOKIE_KEY = "refresh_token"
REFRESH_TOKEN_MAX_AGE = 7 * 24 * 60 * 60  # 7天（秒）


def _set_refresh_cookie(response: Response, refresh_token: str) -> None:
    """
    在响应中设置 Refresh Token Cookie

    学习要点：
    - httponly=True: JavaScript 无法访问此 Cookie（防止 XSS 攻击窃取 Token）
    - secure=True: 仅通过 HTTPS 传输（生产环境必须开启）
    - samesite="lax": 防止 CSRF 攻击
    - path="/api/v1/auth": 仅在认证相关请求中发送此 Cookie
    """
    response.set_cookie(
        key=REFRESH_TOKEN_COOKIE_KEY,
        value=refresh_token,
        max_age=REFRESH_TOKEN_MAX_AGE,
        httponly=True,       # 前端 JS 无法读取
        secure=False,        # 开发环境用 HTTP，生产环境改为 True
        samesite="lax",      # 防 CSRF
        path="/api/v1/auth",  # 只在认证路由中携带
    )


def _clear_refresh_cookie(response: Response) -> None:
    """清除 Refresh Token Cookie"""
    response.delete_cookie(
        key=REFRESH_TOKEN_COOKIE_KEY,
        path="/api/v1/auth",
    )


# ============================
# API 端点
# ============================

@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=201,
    summary="用户注册",
    description="创建新用户账号并返回认证令牌",
)
async def register(
    data: RegisterRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """
    注册新用户

    - 验证邮箱唯一性
    - 密码 bcrypt 哈希存储
    - 返回 Access Token + 设置 Refresh Token Cookie
    """
    user, access_token, refresh_token = await register_user(data, db)

    # 设置 Refresh Token 到 httpOnly Cookie
    _set_refresh_cookie(response, refresh_token)

    return TokenResponse(access_token=access_token)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="用户登录",
    description="使用邮箱和密码登录，返回认证令牌",
)
async def login(
    data: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """
    用户登录

    - 验证邮箱和密码
    - 返回 Access Token + 设置 Refresh Token Cookie
    """
    user, access_token, refresh_token = await login_user(data.email, data.password, db)

    _set_refresh_cookie(response, refresh_token)

    return TokenResponse(access_token=access_token)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="刷新令牌",
    description="使用 Refresh Token 获取新的 Access Token",
)
async def refresh(
    response: Response,
    refresh_token: str | None = Cookie(None, alias=REFRESH_TOKEN_COOKIE_KEY),
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """
    刷新 Access Token

    学习要点：
    - Cookie() 从请求的 Cookie 中提取值
    - alias 参数指定 Cookie 的键名
    - Token 轮转：每次刷新同时更新 access 和 refresh token
    """
    if refresh_token is None:
        raise UnauthorizedException(detail="未提供刷新令牌，请重新登录")

    new_access_token, new_refresh_token = await refresh_tokens(refresh_token, db)

    # 更新 Cookie 中的 Refresh Token（Token 轮转）
    _set_refresh_cookie(response, new_refresh_token)

    return TokenResponse(access_token=new_access_token)


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="用户登出",
    description="使当前令牌失效并清除 Cookie",
)
async def logout(
    response: Response,
    current_user: User = Depends(get_current_user),
) -> MessageResponse:
    """
    用户登出

    - 将 Access Token 加入 Redis 黑名单（TODO: 任务 8.5）
    - 清除 Refresh Token Cookie
    """
    # TODO: 从请求中获取 token payload，加入黑名单
    # await logout_user(token_payload)

    # 清除 Refresh Token Cookie
    _clear_refresh_cookie(response)

    return MessageResponse(message="已成功登出")
