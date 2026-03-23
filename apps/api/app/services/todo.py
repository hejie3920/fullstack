"""
Todo 服务层

包含 Todo 的所有业务逻辑：创建、列表（分页/过滤/排序/搜索）、
详情、更新、删除、状态变更、批量操作。

学习要点：
1. SQLAlchemy 2.0 的 select() 语法构建查询
2. 分页实现：OFFSET + LIMIT + COUNT
3. 过滤实现：WHERE 条件动态拼接
4. 排序实现：ORDER BY 动态选择
5. 搜索实现：ILIKE 模糊匹配（不区分大小写）
6. 事务管理：一次操作中包含多个数据库写入
7. Cache-Aside 模式：读时查缓存 → 写时删缓存

架构层级：
  路由层 (todos.py) → 服务层 (这里) → 数据库层 (SQLAlchemy)
"""

import math
import uuid

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import NotFoundException
from app.models.todo import (
    ActivityAction,
    ActivityLog,
    Tag,
    Todo,
    TodoPriority,
    TodoStatus,
    TodoTag,
)
from app.schemas.todo import (
    CreateTodoRequest,
    PaginatedResponse,
    TodoResponse,
    UpdateTodoRequest,
)
from app.services.cache import (
    cache_delete_pattern,
    cache_get_json,
    cache_set_json,
    make_cache_key,
)


# ============================
# 创建 Todo
# ============================
async def create_todo(
    data: CreateTodoRequest,
    user_id: uuid.UUID,
    db: AsyncSession,
) -> Todo:
    """
    创建新的 Todo

    流程：
    1. 创建 Todo 记录
    2. 如果提供了 tag_ids，关联对应的标签
    3. 记录操作日志
    4. 返回完整的 Todo 对象（含标签）
    """
    # 步骤1：创建 Todo 对象
    todo = Todo(
        title=data.title,
        description=data.description,
        priority=TodoPriority(data.priority),
        due_date=data.due_date,
        user_id=user_id,
    )
    db.add(todo)
    await db.flush()  # flush 生成 ID 但不提交事务（后续还要操作）

    # 步骤2：关联标签（如果提供了 tag_ids）
    if data.tag_ids:
        await _sync_todo_tags(todo.id, data.tag_ids, user_id, db)

    # 步骤3：记录操作日志
    activity = ActivityLog(
        todo_id=todo.id,
        user_id=user_id,
        action=ActivityAction.CREATED,
        changes={
            "title": data.title,
            "priority": data.priority,
            "status": "pending",
        },
    )
    db.add(activity)

    # 步骤4：提交事务
    await db.commit()

    # 步骤5：清除该用户的 Todo 列表缓存（写操作后失效缓存）
    await _invalidate_todo_cache(user_id)

    # 重新查询以加载关联的标签
    return await get_todo_by_id(todo.id, user_id, db)


# ============================
# 列表查询（分页 + 过滤 + 排序 + 搜索）
# ============================
async def list_todos(
    user_id: uuid.UUID,
    db: AsyncSession,
    *,
    page: int = 1,
    limit: int = 20,
    status: str | None = None,
    priority: str | None = None,
    tag_id: uuid.UUID | None = None,
    search: str | None = None,
    sort_by: str = "created_at",
    order: str = "desc",
) -> PaginatedResponse:
    """
    分页查询 Todo 列表

    学习要点：
    - 动态构建查询：根据传入的过滤条件逐步添加 WHERE 子句
    - 分页原理：先查总数(COUNT)，再查当前页数据(OFFSET+LIMIT)
    - ILIKE：PostgreSQL 的不区分大小写的 LIKE 查询

    参数说明：
    - page: 页码（从1开始）
    - limit: 每页数量（默认20，最大100）
    - status: 按状态过滤
    - priority: 按优先级过滤
    - tag_id: 按标签过滤
    - search: 标题模糊搜索
    - sort_by: 排序字段（created_at, due_date, priority）
    - order: 排序方向（asc, desc）
    """
    # --- Cache-Aside 模式：先查缓存 ---
    # 将查询参数哈希为缓存键，相同查询条件 → 相同缓存键
    cache_key = make_cache_key(
        "todo:list",
        user_id=str(user_id),
        page=page,
        limit=limit,
        status=status,
        priority=priority,
        tag_id=str(tag_id) if tag_id else None,
        search=search,
        sort_by=sort_by,
        order=order,
    )

    # 尝试从缓存获取（命中则直接返回，跳过数据库查询）
    cached = await cache_get_json(cache_key)
    if cached is not None:
        return PaginatedResponse(**cached)

    # --- 缓存未命中，查询数据库 ---

    # 构建基础查询：只查当前用户的 Todo
    query = select(Todo).where(Todo.user_id == user_id)

    # --- 动态添加过滤条件 ---
    if status:
        query = query.where(Todo.status == TodoStatus(status))

    if priority:
        query = query.where(Todo.priority == TodoPriority(priority))

    if tag_id:
        # 通过子查询过滤：找到关联了指定标签的 Todo
        query = query.where(
            Todo.id.in_(
                select(TodoTag.todo_id).where(TodoTag.tag_id == tag_id)
            )
        )

    if search:
        # ILIKE：不区分大小写的模糊匹配
        # % 是通配符，%keyword% 表示包含 keyword 的任意字符串
        query = query.where(Todo.title.ilike(f"%{search}%"))

    # --- 查询总数（分页需要） ---
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    # --- 添加排序 ---
    sort_column = _get_sort_column(sort_by)
    if order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    # --- 分页（OFFSET + LIMIT） ---
    offset = (page - 1) * limit
    query = query.offset(offset).limit(limit)

    # --- 预加载标签（避免 N+1 查询问题） ---
    query = query.options(selectinload(Todo.tags))

    # --- 执行查询 ---
    result = await db.execute(query)
    todos = result.scalars().all()

    # --- 构建分页响应 ---
    total_pages = math.ceil(total / limit) if total > 0 else 1

    response = PaginatedResponse(
        items=[TodoResponse.model_validate(t) for t in todos],
        total=total,
        page=page,
        limit=limit,
        total_pages=total_pages,
    )

    # --- 写入缓存（TTL 30 秒） ---
    # 将分页响应序列化为 JSON 存入 Redis
    await cache_set_json(cache_key, response.model_dump(), ttl=30)

    return response


# ============================
# 获取单个 Todo 详情
# ============================
async def get_todo_by_id(
    todo_id: uuid.UUID,
    user_id: uuid.UUID,
    db: AsyncSession,
) -> Todo:
    """
    获取指定 ID 的 Todo（含标签）

    安全要点：
    - 同时检查 todo_id 和 user_id，防止越权访问
    - 如果 Todo 不存在或不属于当前用户，统一返回 404（不返回 403，避免信息泄露）
    """
    query = (
        select(Todo)
        .where(Todo.id == todo_id, Todo.user_id == user_id)
        .options(selectinload(Todo.tags))
    )
    result = await db.execute(query)
    todo = result.scalar_one_or_none()

    if todo is None:
        raise NotFoundException(detail="Todo 不存在")

    return todo


# ============================
# 更新 Todo
# ============================
async def update_todo(
    todo_id: uuid.UUID,
    data: UpdateTodoRequest,
    user_id: uuid.UUID,
    db: AsyncSession,
) -> Todo:
    """
    更新 Todo 的字段

    学习要点：
    - PATCH 语义：只更新传入的字段，未传入的保持不变
    - exclude_unset=True：区分 "没传" 和 "传了 null"
    - 变更前后对比：记录到 ActivityLog 中
    """
    todo = await get_todo_by_id(todo_id, user_id, db)

    # 获取实际传入的字段
    update_data = data.model_dump(exclude_unset=True)

    # 记录变更前的值（用于操作日志）
    changes_before = {}
    changes_after = {}

    # 处理标签更新（特殊逻辑）
    tag_ids = update_data.pop("tag_ids", None)

    # 逐个更新普通字段
    for field, value in update_data.items():
        old_value = getattr(todo, field)
        # 枚举字段需要转换
        if field == "priority" and value is not None:
            value = TodoPriority(value)
        if str(old_value) != str(value):
            changes_before[field] = str(old_value)
            changes_after[field] = str(value)
            setattr(todo, field, value)

    # 处理标签关联
    if tag_ids is not None:
        await _sync_todo_tags(todo_id, tag_ids, user_id, db)

    # 记录操作日志（只在有实际变更时记录）
    if changes_before or tag_ids is not None:
        activity = ActivityLog(
            todo_id=todo.id,
            user_id=user_id,
            action=ActivityAction.UPDATED,
            changes={"before": changes_before, "after": changes_after},
        )
        db.add(activity)

    await db.commit()

    # 写操作后失效缓存
    await _invalidate_todo_cache(user_id)

    return await get_todo_by_id(todo_id, user_id, db)


# ============================
# 删除 Todo
# ============================
async def delete_todo(
    todo_id: uuid.UUID,
    user_id: uuid.UUID,
    db: AsyncSession,
) -> None:
    """
    删除 Todo（硬删除）

    学习要点：
    - 由于 Todo 模型设置了 cascade="all, delete-orphan"
    - 删除 Todo 会自动级联删除关联的 TodoTag 和 ActivityLog
    """
    todo = await get_todo_by_id(todo_id, user_id, db)

    # 记录删除日志（在删除之前记录）
    activity = ActivityLog(
        todo_id=todo.id,
        user_id=user_id,
        action=ActivityAction.DELETED,
        changes={"title": todo.title, "status": todo.status.value},
    )
    db.add(activity)

    await db.delete(todo)
    await db.commit()

    # 写操作后失效缓存
    await _invalidate_todo_cache(user_id)


# ============================
# 变更 Todo 状态
# ============================
async def change_todo_status(
    todo_id: uuid.UUID,
    new_status: str,
    user_id: uuid.UUID,
    db: AsyncSession,
) -> Todo:
    """
    变更 Todo 的状态

    单独的端点，因为状态变更是最频繁的操作，
    且需要记录专门的状态变更日志。
    """
    todo = await get_todo_by_id(todo_id, user_id, db)

    old_status = todo.status.value
    todo.status = TodoStatus(new_status)

    # 记录状态变更日志
    activity = ActivityLog(
        todo_id=todo.id,
        user_id=user_id,
        action=ActivityAction.STATUS_CHANGED,
        changes={"from": old_status, "to": new_status},
    )
    db.add(activity)

    await db.commit()

    # 写操作后失效缓存
    await _invalidate_todo_cache(user_id)

    return await get_todo_by_id(todo_id, user_id, db)


# ============================
# 批量更新状态
# ============================
async def batch_update_status(
    todo_ids: list[uuid.UUID],
    new_status: str,
    user_id: uuid.UUID,
    db: AsyncSession,
) -> int:
    """
    批量更新多个 Todo 的状态

    学习要点：
    - 使用 UPDATE ... WHERE 批量更新，一条 SQL 搞定
    - 比逐个更新效率高得多（减少数据库往返次数）
    - returning(Todo.id) 获取实际更新的记录数

    返回：
        实际更新的记录数
    """
    stmt = (
        update(Todo)
        .where(Todo.id.in_(todo_ids), Todo.user_id == user_id)
        .values(status=TodoStatus(new_status))
    )
    result = await db.execute(stmt)
    await db.commit()

    # 批量操作后失效缓存
    await _invalidate_todo_cache(user_id)

    return result.rowcount  # type: ignore[return-value]


# ============================
# 私有辅助函数
# ============================

async def _invalidate_todo_cache(user_id: uuid.UUID) -> None:
    """
    清除指定用户的所有 Todo 列表缓存

    学习要点（Cache-Aside 的写入策略）：
    - 写操作后删除缓存，而不是更新缓存
    - 原因：更新缓存可能在并发场景下导致缓存与数据库不一致
    - 删除缓存后，下次读请求会重新从数据库加载并写入缓存

    缓存键模式：todo:list:{hash} — 通过通配符 * 匹配该用户的所有列表缓存
    注意：make_cache_key 会把 user_id 哈希进键中，所以这里用通配符删除
    """
    # 删除所有 todo:list:* 缓存键（该用户的所有分页/过滤组合）
    await cache_delete_pattern("todo:list:*")


async def _sync_todo_tags(
    todo_id: uuid.UUID,
    tag_ids: list[uuid.UUID],
    user_id: uuid.UUID,
    db: AsyncSession,
) -> None:
    """
    同步 Todo 的标签关联（替换模式）

    流程：
    1. 删除该 Todo 的所有现有标签关联
    2. 创建新的标签关联
    3. 只关联属于当前用户的标签（安全检查）
    """
    from sqlalchemy import delete

    # 步骤1：删除旧关联
    await db.execute(
        delete(TodoTag).where(TodoTag.todo_id == todo_id)
    )

    # 步骤2：验证标签归属并创建新关联
    if tag_ids:
        # 查询属于当前用户的有效标签
        valid_tags = await db.execute(
            select(Tag.id).where(Tag.id.in_(tag_ids), Tag.user_id == user_id)
        )
        valid_tag_ids = {row[0] for row in valid_tags.all()}

        # 只关联有效的标签
        for tid in valid_tag_ids:
            db.add(TodoTag(todo_id=todo_id, tag_id=tid))


def _get_sort_column(sort_by: str):
    """
    根据排序字段名获取对应的 SQLAlchemy 列对象

    支持的排序字段：
    - created_at: 创建时间（默认）
    - due_date: 截止日期
    - priority: 优先级
    - title: 标题
    """
    sort_map = {
        "created_at": Todo.created_at,
        "due_date": Todo.due_date,
        "priority": Todo.priority,
        "title": Todo.title,
        "updated_at": Todo.updated_at,
    }
    return sort_map.get(sort_by, Todo.created_at)
