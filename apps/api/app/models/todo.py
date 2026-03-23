"""
Todo 模型 + Tag 模型 + TodoTag 关联表 + ActivityLog 模型

这个文件包含 TodoList 的核心数据模型。

学习要点：
- 枚举类型（Enum）在 SQLAlchemy 中的使用
- 外键（ForeignKey）定义一对多关系
- 多对多关系通过关联表（TodoTag）实现
- JSONB 类型存储灵活的 JSON 数据
- 复合索引（Index）优化查询性能
- GIN 索引加速 JSONB 查询

数据模型关系图：
  User ──1:N──▶ Todo ──N:N──▶ Tag
                  │
                  └──1:N──▶ ActivityLog
"""

import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Index,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# ============================
# 枚举类型定义
# ============================
# Python 的 enum.Enum 映射到 PostgreSQL 的 ENUM 类型
# 数据库层面会创建自定义类型，约束只能存入指定的值

class TodoStatus(str, enum.Enum):
    """
    Todo 状态枚举

    继承 str 使得枚举值可以直接与字符串比较：
    TodoStatus.PENDING == "pending"  # True
    """
    PENDING = "pending"           # 待办
    IN_PROGRESS = "in_progress"   # 进行中
    COMPLETED = "completed"       # 已完成
    ARCHIVED = "archived"         # 已归档


class TodoPriority(str, enum.Enum):
    """Todo 优先级枚举"""
    LOW = "low"        # 低优先级
    MEDIUM = "medium"  # 中优先级
    HIGH = "high"      # 高优先级


class ActivityAction(str, enum.Enum):
    """操作日志的动作类型"""
    CREATED = "created"                 # 创建
    UPDATED = "updated"                 # 更新
    STATUS_CHANGED = "status_changed"   # 状态变更
    DELETED = "deleted"                 # 删除


# ============================
# TodoTag 多对多关联表
# ============================
class TodoTag(Base):
    """
    Todo 和 Tag 的多对多关联表

    学习要点：
    - 多对多关系需要一个中间表来存储对应关系
    - 复合主键：(todo_id, tag_id) 组合起来作为主键
    - 这意味着同一个 Todo 不能重复关联同一个 Tag

    数据库表结构：
    ┌──────────┬──────────┐
    │ todo_id  │ tag_id   │  ← 复合主键
    ├──────────┼──────────┤
    │ uuid-1   │ uuid-a   │
    │ uuid-1   │ uuid-b   │  ← todo-1 有两个标签
    │ uuid-2   │ uuid-a   │  ← tag-a 被两个 todo 使用
    └──────────┴──────────┘
    """

    __tablename__ = "todo_tags"

    todo_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("todos.id", ondelete="CASCADE"),  # 删除 Todo 时级联删除关联
        primary_key=True,
    )
    tag_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tags.id", ondelete="CASCADE"),  # 删除 Tag 时级联删除关联
        primary_key=True,
    )


# ============================
# Todo 模型
# ============================
class Todo(Base):
    """
    Todo 模型（核心业务实体）

    这是整个应用最重要的模型，包含了多种数据库特性的学习点：
    - 外键关联（user_id → users.id）
    - 枚举类型（status, priority）
    - 可选字段（description, due_date, metadata）
    - JSONB 字段（metadata，存储灵活的扩展数据）
    - 多对多关系（通过 TodoTag 关联 Tag）
    - 一对多关系（关联 ActivityLog）
    """

    __tablename__ = "todos"

    # --- 主键 ---
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # --- 核心字段 ---
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(
        Text,          # Text 类型不限长度（区别于 String(n)）
        nullable=True,
    )

    # --- 外键：关联到用户 ---
    # 每个 Todo 属于一个用户
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),  # 删除用户时级联删除其 Todo
        nullable=False,
    )

    # --- 枚举字段 ---
    status: Mapped[TodoStatus] = mapped_column(
        Enum(TodoStatus, name="todo_status"),  # 创建 PostgreSQL ENUM 类型
        default=TodoStatus.PENDING,
        nullable=False,
    )
    priority: Mapped[TodoPriority] = mapped_column(
        Enum(TodoPriority, name="todo_priority"),
        default=TodoPriority.MEDIUM,
        nullable=False,
    )

    # --- 可选字段 ---
    due_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # --- JSONB 字段 ---
    # JSONB 可以存储任意 JSON 数据，PostgreSQL 会自动索引
    # 适合存储不确定结构的扩展数据
    metadata_: Mapped[dict | None] = mapped_column(
        "metadata",    # 数据库中的列名（避免与 SQLAlchemy 内部属性冲突）
        JSONB,
        nullable=True,
        default=None,
    )

    # --- 时间戳 ---
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # --- ORM 关系 ---
    # 多对一：每个 Todo 属于一个 User
    user: Mapped["User"] = relationship(  # noqa: F821
        back_populates="todos",
    )
    # 多对多：Todo ↔ Tag，通过 TodoTag 关联表
    tags: Mapped[list["Tag"]] = relationship(
        secondary="todo_tags",       # 指定关联表
        back_populates="todos",
        lazy="selectin",             # 查询 Todo 时自动加载关联的 Tags
    )
    # 一对多：一个 Todo 有多条操作日志
    activities: Mapped[list["ActivityLog"]] = relationship(
        back_populates="todo",
        cascade="all, delete-orphan",
        order_by="ActivityLog.created_at.desc()",  # 默认按时间倒序
    )

    # --- 复合索引（高并发查询优化的关键） ---
    __table_args__ = (
        # 索引1：按用户+状态查询（最常用的过滤条件）
        # 例如：SELECT * FROM todos WHERE user_id = ? AND status = 'pending'
        Index("ix_todos_user_status", "user_id", "status"),
        # 索引2：按用户+创建时间查询（分页排序用）
        # 例如：SELECT * FROM todos WHERE user_id = ? ORDER BY created_at DESC
        Index("ix_todos_user_created", "user_id", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<Todo(id={self.id}, title={self.title!r})>"


# ============================
# Tag 模型
# ============================
class Tag(Base):
    """
    标签模型

    用于给 Todo 分类。每个用户有自己的标签体系。
    同一个用户下标签名不能重复（通过联合唯一约束实现）。
    """

    __tablename__ = "tags"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    color: Mapped[str] = mapped_column(
        String(7),          # 十六进制颜色值，如 #FF5733
        default="#6B7280",  # 默认灰色
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    # --- ORM 关系 ---
    user: Mapped["User"] = relationship(  # noqa: F821
        back_populates="tags",
    )
    todos: Mapped[list["Todo"]] = relationship(
        secondary="todo_tags",
        back_populates="tags",
    )

    # --- 联合唯一约束 ---
    # 同一个用户下，标签名不能重复
    __table_args__ = (
        Index("ix_tags_user_name", "user_id", "name", unique=True),
    )

    def __repr__(self) -> str:
        return f"<Tag(id={self.id}, name={self.name!r})>"


# ============================
# ActivityLog 模型
# ============================
class ActivityLog(Base):
    """
    操作日志模型

    记录 Todo 的所有变更历史，类似于 Git 的 commit 历史。

    学习要点：
    - JSONB 字段存储变更的前后值（灵活的非结构化数据）
    - GIN 索引加速 JSONB 查询（PostgreSQL 特有功能）
    - 只记录不修改（append-only），方便审计和回溯

    changes 字段示例：
    - 创建：{"title": "买牛奶", "status": "pending"}
    - 更新：{"before": {"title": "买牛奶"}, "after": {"title": "买脱脂牛奶"}}
    - 状态变更：{"from": "pending", "to": "completed"}
    - 删除：{"title": "买牛奶", "status": "completed"}
    """

    __tablename__ = "activity_logs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    todo_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("todos.id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    action: Mapped[ActivityAction] = mapped_column(
        Enum(ActivityAction, name="activity_action"),
        nullable=False,
    )
    # JSONB 存储变更详情（灵活的非结构化数据）
    changes: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # --- ORM 关系 ---
    todo: Mapped["Todo"] = relationship(
        back_populates="activities",
    )

    # --- 索引 ---
    __table_args__ = (
        # 按 Todo + 时间查询日志（最常用的查询模式）
        Index("ix_activity_todo_created", "todo_id", "created_at"),
        # GIN 索引：加速 JSONB 内容查询
        # 例如：SELECT * FROM activity_logs WHERE changes @> '{"from": "pending"}'
        Index("ix_activity_changes_gin", "changes", postgresql_using="gin"),
    )

    def __repr__(self) -> str:
        return f"<ActivityLog(id={self.id}, action={self.action})>"
