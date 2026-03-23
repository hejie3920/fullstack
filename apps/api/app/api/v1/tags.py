"""
标签路由模块

端点列表：
  GET    /tags      → 列表（含 Todo 数量）
  POST   /tags      → 创建
  PATCH  /tags/:id  → 更新
  DELETE /tags/:id  → 删除
"""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.todo import CreateTagRequest, TagResponse, UpdateTagRequest
from app.services import tag as tag_service

# 创建路由分组
router = APIRouter(prefix="/tags", tags=["标签"])


@router.get(
    "",
    response_model=list[TagResponse],
    summary="获取标签列表",
)
async def list_tags(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[TagResponse]:
    """获取当前用户的所有标签，每个标签包含关联的 Todo 数量"""
    tags = await tag_service.list_tags(current_user.id, db)
    return [TagResponse(**t) for t in tags]


@router.post(
    "",
    response_model=TagResponse,
    status_code=201,
    summary="创建标签",
)
async def create_tag(
    data: CreateTagRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TagResponse:
    """创建新标签，同一用户下标签名不能重复"""
    tag = await tag_service.create_tag(data, current_user.id, db)
    return TagResponse.model_validate(tag)


@router.patch(
    "/{tag_id}",
    response_model=TagResponse,
    summary="更新标签",
)
async def update_tag(
    tag_id: uuid.UUID,
    data: UpdateTagRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TagResponse:
    """更新标签的名称和/或颜色"""
    tag = await tag_service.update_tag(tag_id, data, current_user.id, db)
    return TagResponse.model_validate(tag)


@router.delete(
    "/{tag_id}",
    status_code=204,
    summary="删除标签",
)
async def delete_tag(
    tag_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """删除标签，关联的 TodoTag 会自动清理"""
    await tag_service.delete_tag(tag_id, current_user.id, db)
