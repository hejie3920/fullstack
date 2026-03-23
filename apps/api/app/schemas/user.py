"""
用户相关的 Pydantic Schema

学习要点：
- model_config 中的 from_attributes=True 允许直接从 SQLAlchemy 模型转换
  例如：UserResponse.model_validate(user_orm_object)
- 响应模型不包含敏感字段（如 password_hash）
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserResponse(BaseModel):
    """
    用户信息响应模型

    注意：不包含 password_hash！
    永远不要将密码哈希值返回给前端。
    """
    id: uuid.UUID
    email: EmailStr
    name: str
    avatar: str | None = None
    created_at: datetime
    updated_at: datetime

    # 允许从 ORM 对象直接转换
    model_config = {"from_attributes": True}


class UpdateUserRequest(BaseModel):
    """更新用户信息请求体（所有字段都是可选的）"""
    name: str | None = Field(None, min_length=1, max_length=50, description="显示名称")
    avatar: str | None = Field(None, max_length=500, description="头像 URL")
