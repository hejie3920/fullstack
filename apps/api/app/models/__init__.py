"""
数据库模型入口

统一导出所有 SQLAlchemy 模型。
Alembic 迁移工具会自动发现这里导出的模型来生成迁移文件。

重要：每新增一个模型文件，都要在这里导入！
"""

from app.models.todo import ActivityLog, Tag, Todo, TodoTag  # noqa: F401
from app.models.user import User  # noqa: F401

# 方便外部使用 from app.models import User, Todo, ... 的方式
__all__ = [
    "User",
    "Todo",
    "Tag",
    "TodoTag",
    "ActivityLog",
]
