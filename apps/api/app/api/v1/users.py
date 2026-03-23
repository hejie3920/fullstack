"""
用户路由模块

提供获取和更新当前用户信息的 API 端点。

端点列表：
  GET   /users/me  → 获取当前用户信息
  PATCH /users/me  → 更新当前用户信息
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.user import UpdateUserRequest, UserResponse
from app.services.cache import cache_delete

# 创建路由分组
router = APIRouter(prefix="/users", tags=["用户"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="获取当前用户信息",
)
async def get_me(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """
    获取当前登录用户的个人信息

    学习要点：
    - Depends(get_current_user) 自动完成认证
    - 如果 token 无效，get_current_user 会抛出 401，请求到不了这里
    - response_model=UserResponse 自动过滤掉 password_hash 等敏感字段
    """
    return UserResponse.model_validate(current_user)


@router.patch(
    "/me",
    response_model=UserResponse,
    summary="更新当前用户信息",
)
async def update_me(
    data: UpdateUserRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """
    更新当前用户的个人信息

    学习要点：
    - PATCH 方法用于部分更新（只更新提供的字段）
    - model_dump(exclude_unset=True) 只获取用户实际传入的字段
    - 避免将未传的字段设为 None（区分"没传"和"传了 null"）
    """
    # 获取实际传入的字段（排除未设置的字段）
    update_data = data.model_dump(exclude_unset=True)

    # 逐个更新字段
    for field, value in update_data.items():
        setattr(current_user, field, value)

    # 提交到数据库
    await db.commit()
    await db.refresh(current_user)

    # 清除用户资料缓存（数据变更后失效缓存，下次认证时重建）
    await cache_delete(f"user:profile:{current_user.id}")

    return UserResponse.model_validate(current_user)
