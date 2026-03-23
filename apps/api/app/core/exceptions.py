"""
自定义异常和全局异常处理器

学习要点：
1. 自定义异常类继承 Exception，携带 HTTP 状态码和错误信息
2. FastAPI 的 exception_handler 装饰器可以捕获指定异常并返回统一格式的错误响应
3. 所有 API 错误都应该返回一致的 JSON 结构，方便前端统一处理

错误响应统一格式：
{
    "detail": "错误描述",
    "status_code": 400
}
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.logging import get_logger

# 异常处理器专用日志器
logger = get_logger("app.exceptions")


# ============================
# 自定义异常类
# ============================

class AppException(Exception):
    """
    应用异常基类

    所有业务异常都继承这个类。
    好处：可以在异常处理器中统一捕获所有业务异常。
    """

    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


class NotFoundException(AppException):
    """资源未找到异常（404）"""

    def __init__(self, detail: str = "资源未找到") -> None:
        super().__init__(status_code=404, detail=detail)


class BadRequestException(AppException):
    """请求参数错误异常（400）"""

    def __init__(self, detail: str = "请求参数错误") -> None:
        super().__init__(status_code=400, detail=detail)


class UnauthorizedException(AppException):
    """
    未认证异常（401）

    用于 JWT token 无效、过期、或未提供的情况
    """

    def __init__(self, detail: str = "认证失败，请重新登录") -> None:
        super().__init__(status_code=401, detail=detail)


class ForbiddenException(AppException):
    """
    权限不足异常（403）

    用于用户已认证但无权访问某资源的情况
    """

    def __init__(self, detail: str = "权限不足") -> None:
        super().__init__(status_code=403, detail=detail)


class ConflictException(AppException):
    """
    资源冲突异常（409）

    用于注册时邮箱已存在、标签名重复等情况
    """

    def __init__(self, detail: str = "资源已存在") -> None:
        super().__init__(status_code=409, detail=detail)


class RateLimitException(AppException):
    """
    限流异常（429）

    用于请求频率超过限制的情况
    """

    def __init__(self, detail: str = "请求过于频繁，请稍后重试", retry_after: int = 60) -> None:
        self.retry_after = retry_after  # 建议重试等待时间（秒）
        super().__init__(status_code=429, detail=detail)


# ============================
# 全局异常处理器注册
# ============================

def register_exception_handlers(app: FastAPI) -> None:
    """
    注册全局异常处理器到 FastAPI 应用

    学习要点：
    - @app.exception_handler(ExceptionClass) 捕获指定类型的异常
    - 返回 JSONResponse 确保错误也是 JSON 格式（前端好处理）
    - 注册顺序不影响匹配，FastAPI 会找最具体的异常类匹配

    调用方式（在 main.py 中）：
        from app.core.exceptions import register_exception_handlers
        register_exception_handlers(app)
    """

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        """
        处理所有自定义业务异常

        因为所有业务异常都继承 AppException，
        所以这一个处理器就能捕获所有业务异常。
        """
        # 获取请求上下文中的 request_id（由日志中间件生成）
        request_id = getattr(request.state, "request_id", "unknown")

        # 4xx 错误用 warning 级别，记录但不报警
        logger.warning(
            "业务异常",
            request_id=request_id,
            status_code=exc.status_code,
            detail=exc.detail,
            path=request.url.path,
            method=request.method,
        )

        headers = {}
        # 限流异常额外返回 Retry-After 头
        if isinstance(exc, RateLimitException):
            headers["Retry-After"] = str(exc.retry_after)

        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail, "status_code": exc.status_code},
            headers=headers,
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        """
        兜底异常处理器：捕获所有未预期的异常

        重要：生产环境不应该暴露错误详情（可能泄露敏感信息）！
        只返回通用错误信息，具体错误记录到日志中。
        """
        # 获取请求上下文中的 request_id
        request_id = getattr(request.state, "request_id", "unknown")

        # 5xx 错误用 error 级别 + 完整 traceback，必须触发报警
        logger.exception(
            "未预期的服务器异常",
            request_id=request_id,
            path=request.url.path,
            method=request.method,
            error_type=type(exc).__name__,
            error_detail=str(exc),
        )

        return JSONResponse(
            status_code=500,
            content={"detail": "服务器内部错误", "status_code": 500},
        )
