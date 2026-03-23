"""
Todo 相关的 Pydantic Schema

学习要点：
- 使用 Literal 类型替代 Enum 验证（更 Pythonic）
- 分页响应使用泛型基类
- model_validator 实现跨字段验证
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


# ============================
# 标签 Schema
# ============================

class TagResponse(BaseModel):
    """标签响应模型"""
    id: uuid.UUID
    name: str
    color: str
    todo_count: int | None = None  # 可选：该标签下的 Todo 数量

    model_config = {"from_attributes": True}


class CreateTagRequest(BaseModel):
    """创建标签请求"""
    name: str = Field(..., min_length=1, max_length=50, description="标签名称")
    color: str = Field(
        default="#6B7280",
        pattern=r"^#[0-9a-fA-F]{6}$",
        description="十六进制颜色值",
    )


class UpdateTagRequest(BaseModel):
    """更新标签请求"""
    name: str | None = Field(None, min_length=1, max_length=50)
    color: str | None = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")


# ============================
# Todo Schema
# ============================

class TodoResponse(BaseModel):
    """
    Todo 响应模型

    包含关联的标签列表。
    注意：tags 字段需要在查询时使用 selectin 加载。
    """
    id: uuid.UUID
    title: str
    description: str | None = None
    status: str  # pending / in_progress / completed / archived
    priority: str  # low / medium / high
    due_date: datetime | None = None
    tags: list[TagResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CreateTodoRequest(BaseModel):
    """创建 Todo 请求"""
    title: str = Field(..., min_length=1, max_length=200, description="标题")
    description: str | None = Field(None, max_length=2000, description="描述")
    priority: str = Field(default="medium", pattern=r"^(low|medium|high)$", description="优先级")
    due_date: datetime | None = Field(None, description="截止日期")
    tag_ids: list[uuid.UUID] | None = Field(None, description="关联的标签 ID 列表")


class UpdateTodoRequest(BaseModel):
    """更新 Todo 请求（所有字段可选）"""
    title: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = Field(None, max_length=2000)
    priority: str | None = Field(None, pattern=r"^(low|medium|high)$")
    due_date: datetime | None = None
    tag_ids: list[uuid.UUID] | None = None


class UpdateTodoStatusRequest(BaseModel):
    """更新 Todo 状态请求"""
    status: str = Field(
        ...,
        pattern=r"^(pending|in_progress|completed|archived)$",
        description="新状态",
    )


class BatchUpdateStatusRequest(BaseModel):
    """批量更新 Todo 状态请求"""
    ids: list[uuid.UUID] = Field(..., min_length=1, description="Todo ID 列表")
    status: str = Field(
        ...,
        pattern=r"^(pending|in_progress|completed|archived)$",
        description="目标状态",
    )


# ============================
# 分页 Schema
# ============================

class PaginatedResponse(BaseModel):
    """
    分页响应基类

    学习要点：
    - total: 总记录数（用于前端计算总页数）
    - page/limit: 当前页码和每页数量
    - total_pages: 计算得到的总页数
    """
    items: list[TodoResponse] = []
    total: int = Field(..., description="总记录数")
    page: int = Field(..., description="当前页码")
    limit: int = Field(..., description="每页数量")
    total_pages: int = Field(..., description="总页数")


# ============================
# 操作日志 Schema
# ============================

class ActivityLogResponse(BaseModel):
    """操作日志响应模型"""
    id: uuid.UUID
    todo_id: uuid.UUID
    user_id: uuid.UUID
    action: str  # created / updated / status_changed / deleted
    changes: dict  # JSONB 内容
    created_at: datetime

    model_config = {"from_attributes": True}
