"""
认证相关的 Pydantic Schema（请求/响应模型）

学习要点：
- Pydantic BaseModel 用于数据验证和序列化
- Field() 定义字段约束（最小长度、正则等）
- schema 分为请求模型（Input）和响应模型（Output）
- FastAPI 会自动用 schema 验证请求体，生成 API 文档
"""

from pydantic import BaseModel, EmailStr, Field


# ============================
# 请求模型（前端 → 后端）
# ============================

class RegisterRequest(BaseModel):
    """注册请求体"""
    email: EmailStr = Field(..., description="邮箱地址", examples=["user@example.com"])
    password: str = Field(
        ..., min_length=8, max_length=100,
        description="密码，至少8个字符",
        examples=["mypassword123"],
    )
    name: str = Field(
        ..., min_length=1, max_length=50,
        description="用户显示名称",
        examples=["张三"],
    )


class LoginRequest(BaseModel):
    """登录请求体"""
    email: EmailStr = Field(..., description="邮箱地址")
    password: str = Field(..., min_length=1, description="密码")


# ============================
# 响应模型（后端 → 前端）
# ============================

class TokenResponse(BaseModel):
    """
    认证成功响应

    包含 access_token，refresh_token 通过 httpOnly cookie 返回
    """
    access_token: str = Field(..., description="JWT 访问令牌")
    token_type: str = Field(default="bearer", description="令牌类型")


class MessageResponse(BaseModel):
    """通用消息响应"""
    message: str = Field(..., description="操作结果消息")
