"""
Todo 路由模块

提供 Todo 的完整 CRUD API 端点。

端点列表：
  GET    /todos                → 列表（分页/过滤/排序/搜索）
  POST   /todos                → 创建
  GET    /todos/:id            → 详情
  PATCH  /todos/:id            → 更新
  DELETE /todos/:id            → 删除
  PATCH  /todos/:id/status     → 变更状态
  PATCH  /todos/batch/status   → 批量变更状态
  GET    /todos/:id/activities → 操作历史
"""

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.todo import (
    ActivityLogResponse,
    BatchUpdateStatusRequest,
    CreateTodoRequest,
    PaginatedResponse,
    TodoResponse,
    UpdateTodoRequest,
    UpdateTodoStatusRequest,
)
from app.services import todo as todo_service

# 创建路由分组
router = APIRouter(prefix="/todos", tags=["Todo"])


@router.get(
    "",
    response_model=PaginatedResponse,
    summary="获取 Todo 列表",
    description="分页获取当前用户的 Todo 列表，支持过滤、排序和搜索",
)
async def list_todos(
    # --- 分页参数 ---
    page: int = Query(default=1, ge=1, description="页码，从1开始"),
    limit: int = Query(default=20, ge=1, le=100, description="每页数量，最大100"),
    # --- 过滤参数 ---
    status: str | None = Query(
        default=None,
        pattern=r"^(pending|in_progress|completed|archived)$",
        description="按状态过滤",
    ),
    priority: str | None = Query(
        default=None,
        pattern=r"^(low|medium|high)$",
        description="按优先级过滤",
    ),
    tag_id: uuid.UUID | None = Query(default=None, description="按标签 ID 过滤"),
    search: str | None = Query(default=None, max_length=100, description="按标题搜索"),
    # --- 排序参数 ---
    sort_by: str = Query(
        default="created_at",
        pattern=r"^(created_at|due_date|priority|title|updated_at)$",
        description="排序字段",
    ),
    order: str = Query(
        default="desc",
        pattern=r"^(asc|desc)$",
        description="排序方向",
    ),
    # --- 依赖注入 ---
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PaginatedResponse:
    """
    获取 Todo 列表

    学习要点：
    - Query() 定义查询字符串参数（URL 中 ?key=value 的部分）
    - ge/le 设置最小/最大值约束
    - pattern 使用正则验证参数值
    - 所有参数都是可选的，有合理的默认值
    """
    return await todo_service.list_todos(
        user_id=current_user.id,
        db=db,
        page=page,
        limit=limit,
        status=status,
        priority=priority,
        tag_id=tag_id,
        search=search,
        sort_by=sort_by,
        order=order,
    )


@router.post(
    "",
    response_model=TodoResponse,
    status_code=201,
    summary="创建 Todo",
)
async def create_todo(
    data: CreateTodoRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoResponse:
    """创建新的 Todo，可选关联标签"""
    todo = await todo_service.create_todo(data, current_user.id, db)
    return TodoResponse.model_validate(todo)


@router.get(
    "/{todo_id}",
    response_model=TodoResponse,
    summary="获取 Todo 详情",
)
async def get_todo(
    todo_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoResponse:
    """
    获取指定 Todo 的详情

    学习要点：
    - {todo_id} 是路径参数（Path Parameter）
    - FastAPI 自动将字符串解析为 uuid.UUID 类型
    - 如果格式不正确，自动返回 422 验证错误
    """
    todo = await todo_service.get_todo_by_id(todo_id, current_user.id, db)
    return TodoResponse.model_validate(todo)


@router.patch(
    "/{todo_id}",
    response_model=TodoResponse,
    summary="更新 Todo",
)
async def update_todo(
    todo_id: uuid.UUID,
    data: UpdateTodoRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoResponse:
    """更新 Todo 的字段（部分更新，只更新传入的字段）"""
    todo = await todo_service.update_todo(todo_id, data, current_user.id, db)
    return TodoResponse.model_validate(todo)


@router.delete(
    "/{todo_id}",
    status_code=204,
    summary="删除 Todo",
)
async def delete_todo(
    todo_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    删除指定的 Todo

    学习要点：
    - status_code=204 表示"成功但无内容返回"
    - DELETE 请求成功后通常返回 204 No Content
    """
    await todo_service.delete_todo(todo_id, current_user.id, db)


@router.patch(
    "/{todo_id}/status",
    response_model=TodoResponse,
    summary="变更 Todo 状态",
)
async def change_status(
    todo_id: uuid.UUID,
    data: UpdateTodoStatusRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoResponse:
    """变更 Todo 状态，会记录专门的状态变更日志"""
    todo = await todo_service.change_todo_status(
        todo_id, data.status, current_user.id, db
    )
    return TodoResponse.model_validate(todo)


@router.patch(
    "/batch/status",
    summary="批量变更 Todo 状态",
)
async def batch_update_status(
    data: BatchUpdateStatusRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    批量更新多个 Todo 的状态

    返回实际更新的记录数
    """
    count = await todo_service.batch_update_status(
        data.ids, data.status, current_user.id, db
    )
    return {"updated_count": count}


@router.get(
    "/{todo_id}/activities",
    response_model=list[ActivityLogResponse],
    summary="获取 Todo 操作历史",
)
async def get_activities(
    todo_id: uuid.UUID,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    action: str | None = Query(
        default=None,
        pattern=r"^(created|updated|status_changed|deleted)$",
        description="按操作类型过滤",
    ),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[ActivityLogResponse]:
    """获取指定 Todo 的操作历史记录"""
    # 导入在函数内部，避免循环引用
    from app.services.activity import get_activities_for_todo

    activities = await get_activities_for_todo(
        todo_id=todo_id,
        user_id=current_user.id,
        db=db,
        page=page,
        limit=limit,
        action=action,
    )
    return [ActivityLogResponse.model_validate(a) for a in activities]
