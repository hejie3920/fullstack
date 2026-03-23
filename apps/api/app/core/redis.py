"""
Redis 异步连接管理模块

学习要点：
1. redis.asyncio 是 Redis 的异步 Python 客户端
2. ConnectionPool 管理连接复用，避免每次请求都创建新连接
3. Redis 是内存数据库，速度极快（微秒级响应）
4. 常见用途：缓存、会话存储、限流计数、消息队列

Redis 数据结构速查：
┌─────────────┬──────────────────────┬─────────────────────┐
│ 数据结构     │ 命令示例              │ 用途                │
├─────────────┼──────────────────────┼─────────────────────┤
│ String      │ SET key value        │ 缓存、计数器         │
│ Hash        │ HSET key field value │ 对象存储             │
│ List        │ LPUSH key value      │ 消息队列             │
│ Set         │ SADD key member      │ 去重、标签           │
│ Sorted Set  │ ZADD key score member│ 排行榜               │
└─────────────┴──────────────────────┴─────────────────────┘
"""

import redis.asyncio as aioredis

from app.config import get_settings

# 获取配置
settings = get_settings()

# ============================
# Redis 连接池
# ============================
# 连接池原理：预先创建一组连接，请求时从池中借用，用完归还
# 好处：避免频繁创建/销毁连接的开销
redis_pool = aioredis.ConnectionPool.from_url(
    settings.redis_url,
    max_connections=20,    # 最大连接数
    decode_responses=True,  # 自动将 bytes 解码为 str
)

# ============================
# 创建 Redis 客户端实例
# ============================
redis_client = aioredis.Redis(connection_pool=redis_pool)


async def get_redis() -> aioredis.Redis:
    """
    获取 Redis 客户端（FastAPI 依赖注入）

    使用方式：
        @router.get("/example")
        async def example(redis: aioredis.Redis = Depends(get_redis)):
            await redis.set("key", "value")
            value = await redis.get("key")
    """
    return redis_client


async def close_redis() -> None:
    """
    关闭 Redis 连接池

    在应用关闭时调用（lifespan 的 shutdown 阶段）
    """
    await redis_pool.disconnect()
