"""
用户模型 (User)

对应数据库中的 users 表。
存储用户账号信息，是整个系统的核心实体之一。

学习要点：
- SQLAlchemy 2.0 使用 Mapped[类型] 做类型标注
- mapped_column() 定义列属性
- relationship() 定义 ORM 关系（不影响数据库，只是 Python 层面的便捷访问）
- server_default 在数据库层面设置默认值（不是 Python 层面）
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    """
    用户模型

    字段说明：
    - id: UUID 主键（使用 UUID 而非自增 ID，更适合分布式系统）
    - email: 邮箱，唯一索引（用于登录）
    - password_hash: 密码哈希值（绝不存储明文密码！）
    - name: 显示名称
    - avatar: 头像 URL（可选）
    - created_at: 创建时间（数据库自动生成）
    - updated_at: 更新时间（数据库自动更新）
    """

    __tablename__ = "users"

    # --- 主键 ---
    # UUID 比自增 ID 更安全（不可被猜测）且适合分布式系统
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,  # Python 层面生成 UUID
    )

    # --- 核心字段 ---
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,   # 唯一约束：邮箱不能重复
        index=True,    # 创建索引：加速登录时的邮箱查询
        nullable=False,
    )
    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    avatar: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,  # 头像可以为空
        default=None,
    )

    # --- 时间戳 ---
    # server_default=func.now() 让数据库生成时间，而非 Python
    # 好处：即使多台服务器时间不一致，时间也由数据库统一管理
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),  # INSERT 时数据库自动设置
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),   # INSERT 时自动设置
        onupdate=func.now(),         # UPDATE 时自动更新
        nullable=False,
    )

    # --- ORM 关系（不影响数据库表结构） ---
    # back_populates 建立双向关系：user.todos ↔ todo.user
    todos: Mapped[list["Todo"]] = relationship(  # noqa: F821
        back_populates="user",
        cascade="all, delete-orphan",  # 删除用户时级联删除其所有 Todo
    )
    tags: Mapped[list["Tag"]] = relationship(  # noqa: F821
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        """调试时显示的字符串表示"""
        return f"<User(id={self.id}, email={self.email})>"
