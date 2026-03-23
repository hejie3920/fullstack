"""
标签服务层

包含标签的 CRUD 业务逻辑。

学习要点：
1. func.count() 聚合函数统计关联数量
2. 联合唯一约束的错误处理
3. 级联删除：删除标签时自动清理 TodoTag 关联
"""

import uuid

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.models.todo import Tag, TodoTag
from app.schemas.todo import CreateTagRequest, UpdateTagRequest


async def create_tag(
    data: CreateTagRequest,
    user_id: uuid.UUID,
    db: AsyncSession,
) -> Tag:
    """
    创建新标签

    检查同一用户下标签名是否重复（联合唯一约束）
    """
    # 检查是否已存在同名标签
    existing = await db.execute(
        select(Tag).where(Tag.user_id == user_id, Tag.name == data.name)
    )
    if existing.scalar_one_or_none() is not None:
        raise ConflictException(detail=f"标签 '{data.name}' 已存在")

    tag = Tag(
        name=data.name,
        color=data.color,
        user_id=user_id,
    )
    db.add(tag)
    await db.commit()
    await db.refresh(tag)
    return tag


async def list_tags(
    user_id: uuid.UUID,
    db: AsyncSession,
) -> list[dict]:
    """
    获取当前用户的所有标签（含每个标签下的 Todo 数量）

    学习要点：
    - outerjoin：左外连接，确保没有关联 Todo 的标签也能返回
    - func.count()：聚合函数，统计每个标签关联的 Todo 数量
    - group_by：按标签分组，配合聚合函数使用

    SQL 等效：
    SELECT tags.*, COUNT(todo_tags.todo_id) as todo_count
    FROM tags
    LEFT OUTER JOIN todo_tags ON tags.id = todo_tags.tag_id
    WHERE tags.user_id = :user_id
    GROUP BY tags.id
    ORDER BY tags.name
    """
    query = (
        select(Tag, func.count(TodoTag.todo_id).label("todo_count"))
        .outerjoin(TodoTag, Tag.id == TodoTag.tag_id)
        .where(Tag.user_id == user_id)
        .group_by(Tag.id)
        .order_by(Tag.name)
    )
    result = await db.execute(query)
    rows = result.all()

    # 将查询结果转换为包含 todo_count 的字典列表
    return [
        {
            "id": tag.id,
            "name": tag.name,
            "color": tag.color,
            "todo_count": count,
        }
        for tag, count in rows
    ]


async def update_tag(
    tag_id: uuid.UUID,
    data: UpdateTagRequest,
    user_id: uuid.UUID,
    db: AsyncSession,
) -> Tag:
    """更新标签信息"""
    tag = await _get_tag_by_id(tag_id, user_id, db)

    update_data = data.model_dump(exclude_unset=True)

    # 如果修改了名称，检查是否与已有标签重名
    if "name" in update_data and update_data["name"] != tag.name:
        existing = await db.execute(
            select(Tag).where(
                Tag.user_id == user_id,
                Tag.name == update_data["name"],
                Tag.id != tag_id,  # 排除自身
            )
        )
        if existing.scalar_one_or_none() is not None:
            raise ConflictException(detail=f"标签 '{update_data['name']}' 已存在")

    for field, value in update_data.items():
        setattr(tag, field, value)

    await db.commit()
    await db.refresh(tag)
    return tag


async def delete_tag(
    tag_id: uuid.UUID,
    user_id: uuid.UUID,
    db: AsyncSession,
) -> None:
    """
    删除标签

    学习要点：
    - 删除标签时，TodoTag 关联表中的记录会因外键的 ondelete="CASCADE" 自动删除
    - 但 Todo 本身不会被删除（只是失去了这个标签）
    """
    tag = await _get_tag_by_id(tag_id, user_id, db)
    await db.delete(tag)
    await db.commit()


async def _get_tag_by_id(
    tag_id: uuid.UUID,
    user_id: uuid.UUID,
    db: AsyncSession,
) -> Tag:
    """获取指定标签（同时验证归属权）"""
    result = await db.execute(
        select(Tag).where(Tag.id == tag_id, Tag.user_id == user_id)
    )
    tag = result.scalar_one_or_none()
    if tag is None:
        raise NotFoundException(detail="标签不存在")
    return tag
