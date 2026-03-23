"""
中间件模块

包含 CORS 之外的自定义中间件。

学习要点：
1. 中间件在每个请求的前后执行，类似 Express 的 app.use()
2. 限流中间件使用 Redis 的 INCR + EXPIRE 实现滑动窗口
3. 日志中间件记录每个请求的 request_id、方法、路径、状态码和耗时
4. 中间件处理顺序：请求 → 中间件1 → 中间件2 → 路由 → 中间件2 → 中间件1 → 响应

限流算法 - 固定窗口计数器：
┌─────────────────────────────────────────┐
│  时间窗口：1 分钟                         │
│                                         │
│  Redis Key: rate_limit:{user_ip}:{分钟}  │
│  Redis Value: 当前窗口内的请求次数         │
│  TTL: 60 秒                              │
│                                         │
│  请求到达 → INCR 计数器                   │
│          → 首次创建时设置 60s TTL         │
│          → 计数 > 100 → 返回 429          │
│          → 计数 ≤ 100 → 放行              │
└─────────────────────────────────────────┘

日志中间件工作流程：
┌─────────────────────────────────────────┐
│  请求到达 → 生成 request_id (UUID)       │
│          → 记录开始时间                   │
│          → 执行路由处理                   │
│          → 计算耗时                       │
│          → 输出结构化日志 (JSON)          │
│          → 设置 X-Request-ID 响应头      │
└─────────────────────────────────────────┘
"""

import time
import uuid as uuid_mod

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from app.config import get_settings
from app.core.logging import get_logger
from app.core.redis import redis_client

settings = get_settings()

# 获取模块级日志器
logger = get_logger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    API 限流中间件

    基于 IP 地址的固定窗口限流。
    每个 IP 每分钟最多 100 次请求（可在配置中调整）。

    响应头：
    - X-RateLimit-Limit: 每分钟最大请求数
    - X-RateLimit-Remaining: 当前窗口剩余请求数
    - Retry-After: 超限时，建议等待的秒数
    """

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        # 健康检查和文档端点不限流
        if request.url.path in ("/docs", "/redoc", "/openapi.json", "/"):
            return await call_next(request)
        if "/health/" in request.url.path:
            return await call_next(request)

        # 获取客户端 IP（如果经过代理，取 X-Forwarded-For）
        client_ip = request.client.host if request.client else "unknown"
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            client_ip = forwarded.split(",")[0].strip()

        # 构建限流键：rate_limit:{ip}:{当前分钟时间戳}
        current_minute = int(time.time()) // 60
        rate_key = f"rate_limit:{client_ip}:{current_minute}"

        try:
            # 原子操作：递增计数器
            current_count = await redis_client.incr(rate_key)

            # 首次创建时设置 TTL（60 秒后自动清理）
            if current_count == 1:
                await redis_client.expire(rate_key, 60)

            # 计算剩余配额
            limit = settings.rate_limit_per_minute
            remaining = max(0, limit - current_count)

            # 检查是否超限
            if current_count > limit:
                from fastapi.responses import JSONResponse
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "请求过于频繁，请稍后重试",
                        "status_code": 429,
                    },
                    headers={
                        "X-RateLimit-Limit": str(limit),
                        "X-RateLimit-Remaining": "0",
                        "Retry-After": "60",
                    },
                )

            # 放行请求
            response = await call_next(request)

            # 在响应头中添加限流信息（方便前端显示）
            response.headers["X-RateLimit-Limit"] = str(limit)
            response.headers["X-RateLimit-Remaining"] = str(remaining)

            return response

        except Exception:
            # Redis 不可用时，降级为不限流（保证服务可用性）
            return await call_next(request)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    请求日志中间件

    为每个 HTTP 请求生成唯一的 request_id，并记录以下信息：
    - request_id: 请求唯一标识（UUID），用于链路追踪
    - method: HTTP 方法（GET, POST, PUT, DELETE 等）
    - path: 请求路径
    - status_code: 响应状态码
    - duration_ms: 请求处理耗时（毫秒）
    - client_ip: 客户端 IP 地址

    学习要点：
    1. request_id 的作用：在微服务架构中，一个用户请求可能经过多个服务
       通过 request_id 可以将所有相关日志串联起来，形成完整的调用链路。
    2. 性能度量：记录每个请求的耗时，帮助发现慢接口。
    3. 异常捕获：即使请求处理失败，也记录错误日志（包含堆栈信息）。

    日志输出示例（JSON 格式）：
    {
        "event": "HTTP 请求完成",
        "request_id": "550e8400-e29b-41d4-a716-446655440000",
        "method": "GET",
        "path": "/api/v1/todos",
        "status_code": 200,
        "duration_ms": 45.2,
        "client_ip": "192.168.1.100",
        "timestamp": "2024-01-15T10:30:00.000Z",
        "level": "info"
    }
    """

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        # 生成唯一的请求 ID
        # 如果上游服务（网关/代理）已经生成了 request_id，优先使用
        request_id = request.headers.get(
            "X-Request-ID",
            str(uuid_mod.uuid4()),
        )

        # 将 request_id 存入请求的 state，路由函数中可以通过 request.state.request_id 获取
        request.state.request_id = request_id

        # 获取客户端 IP
        client_ip = request.client.host if request.client else "unknown"
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            client_ip = forwarded.split(",")[0].strip()

        # 绑定请求上下文到日志器
        # 后续在这个请求中调用 logger 时，自动携带 request_id
        log = logger.bind(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            client_ip=client_ip,
        )

        # 记录请求开始时间
        start_time = time.perf_counter()

        try:
            # 执行下游中间件和路由处理
            response = await call_next(request)

            # 计算耗时（毫秒）
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)

            # 根据状态码选择日志级别
            # 4xx 客户端错误用 warning，5xx 服务端错误用 error
            if response.status_code >= 500:
                log.error(
                    "HTTP 请求完成",
                    status_code=response.status_code,
                    duration_ms=duration_ms,
                )
            elif response.status_code >= 400:
                log.warning(
                    "HTTP 请求完成",
                    status_code=response.status_code,
                    duration_ms=duration_ms,
                )
            else:
                log.info(
                    "HTTP 请求完成",
                    status_code=response.status_code,
                    duration_ms=duration_ms,
                )

            # 在响应头中添加 request_id
            # 前端可以用这个值来报告问题、方便排查
            response.headers["X-Request-ID"] = request_id

            return response

        except Exception as exc:
            # 捕获未处理的异常，记录错误日志
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
            log.exception(
                "请求处理异常",
                duration_ms=duration_ms,
                error=str(exc),
            )
            # 继续抛出异常，让 FastAPI 的异常处理器处理
            raise
