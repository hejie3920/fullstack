"""
操作日志服务层

提供操作日志的创建和查询功能。

学习要点：
1. append-only 模式：日志只增不改不删（审计需求）
2. JSONB 查询：使用 PostgreSQL 的 JSONB 操作符
"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.models.todo import ActivityAction, ActivityLog, Todo


async def get_activities_for_todo(
    todo_id: uuid.UUID,
    user_id: uuid.UUID,
    db: AsyncSession,
    *,
    page: int = 1,
    limit: int = 20,
    action: str | None = None,
) -> list[ActivityLog]:
    """
    获取指定 Todo 的操作日志

    学习要点：
    - 先验证 Todo 归属权（安全检查）
    - 支持按操作类型过滤
    - 按时间倒序排列（最新的在前）
    """
    # 安全检查：确认 Todo 属于当前用户
    todo_check = await db.execute(
        select(Todo.id).where(Todo.id == todo_id, Todo.user_id == user_id)
    )
    if todo_check.scalar_one_or_none() is None:
        raise NotFoundException(detail="Todo 不存在")

    # 构建查询
    query = (
        select(ActivityLog)
        .where(ActivityLog.todo_id == todo_id)
        .order_by(ActivityLog.created_at.desc())
    )

    # 按操作类型过滤
    if action:
        query = query.where(ActivityLog.action == ActivityAction(action))

    # 分页
    offset = (page - 1) * limit
    query = query.offset(offset).limit(limit)

    result = await db.execute(query)
    return list(result.scalars().all())
