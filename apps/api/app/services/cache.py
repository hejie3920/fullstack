"""
缓存服务层

提供通用的 Redis 缓存操作工具函数。

学习要点：
1. Cache-Aside 模式（旁路缓存）：
   读取：先查缓存 → 命中直接返回 → 未命中查数据库 → 写入缓存 → 返回
   写入：写数据库 → 删除缓存（下次读取时重建缓存）

   ┌────────┐     ①查缓存     ┌────────┐
   │  应用   │──────────────▶│  Redis  │
   │        │◀──────────────│        │
   │        │    ②命中返回    │        │
   │        │                └────────┘
   │        │    ③未命中
   │        │──────────────▶┌────────┐
   │        │◀──────────────│   PG   │
   └────────┘    ④查数据库    └────────┘
        │
        │ ⑤写入缓存
        ▼
   ┌────────┐
   │  Redis  │
   └────────┘

2. TTL（Time To Live）：缓存过期时间
   - 太短：缓存命中率低，数据库压力大
   - 太长：数据不一致的窗口期长
   - 推荐：热数据 30s ~ 5min，冷数据 1h+

3. 缓存键设计：
   - 有意义的前缀 + 唯一标识
   - 例如：todo:list:{user_id}:{hash(query_params)}
"""

import hashlib
import json
from typing import Any

import redis.asyncio as aioredis

from app.core.redis import redis_client


# ============================
# 通用缓存操作
# ============================

async def cache_get(key: str) -> str | None:
    """
    从缓存中获取值

    返回：
        缓存命中返回字符串值，未命中返回 None
    """
    try:
        return await redis_client.get(key)
    except Exception:
        # Redis 不可用时不应该影响正常业务
        # 降级为直接查询数据库
        return None


async def cache_set(key: str, value: str, ttl: int = 30) -> None:
    """
    设置缓存值

    参数：
        key: 缓存键
        value: 缓存值（字符串）
        ttl: 过期时间（秒），默认 30 秒
    """
    try:
        await redis_client.setex(key, ttl, value)
    except Exception:
        # Redis 不可用时静默失败
        pass


async def cache_delete(key: str) -> None:
    """删除指定缓存键"""
    try:
        await redis_client.delete(key)
    except Exception:
        pass


async def cache_delete_pattern(pattern: str) -> None:
    """
    按模式批量删除缓存键

    学习要点：
    - SCAN 命令替代 KEYS 命令，避免阻塞 Redis
    - KEYS 会一次性返回所有匹配的键（大数据量时会阻塞）
    - SCAN 是游标遍历，每次返回一小批，不会阻塞

    参数：
        pattern: 匹配模式，支持通配符 *
        例如："todo:list:user123:*" 删除某用户的所有 Todo 列表缓存
    """
    try:
        cursor = 0
        while True:
            cursor, keys = await redis_client.scan(cursor=cursor, match=pattern, count=100)
            if keys:
                await redis_client.delete(*keys)
            if cursor == 0:
                break
    except Exception:
        pass


# ============================
# JSON 缓存操作（存储复杂对象）
# ============================

async def cache_get_json(key: str) -> Any | None:
    """从缓存中获取 JSON 对象"""
    raw = await cache_get(key)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


async def cache_set_json(key: str, value: Any, ttl: int = 30) -> None:
    """将对象序列化为 JSON 后存入缓存"""
    try:
        raw = json.dumps(value, default=str, ensure_ascii=False)
        await cache_set(key, raw, ttl)
    except Exception:
        pass


# ============================
# 缓存键生成工具
# ============================

def make_cache_key(prefix: str, **kwargs: Any) -> str:
    """
    生成缓存键

    将查询参数哈希化，确保相同的查询条件生成相同的缓存键。

    示例：
    make_cache_key("todo:list", user_id="abc", status="pending", page=1)
    → "todo:list:a1b2c3d4e5f6"

    参数：
        prefix: 缓存键前缀
        **kwargs: 查询参数（会被序列化后哈希）
    """
    # 过滤掉 None 值，排序保证相同参数生成相同哈希
    params = {k: v for k, v in sorted(kwargs.items()) if v is not None}
    params_str = json.dumps(params, default=str, sort_keys=True)
    # 使用 MD5 哈希（这里不需要加密安全性，只需要唯一性）
    params_hash = hashlib.md5(params_str.encode()).hexdigest()[:12]
    return f"{prefix}:{params_hash}"
