"""
健康检查路由模块

提供 K8s 的 Liveness 和 Readiness 探针端点。

学习要点：
1. Liveness Probe（存活探针）：检查进程是否存活
   - 如果失败，K8s 会重启 Pod
   - 只检查进程本身，不检查外部依赖
2. Readiness Probe（就绪探针）：检查服务是否准备好接收流量
   - 如果失败，K8s 将 Pod 从 Service 的端点列表中移除
   - 检查数据库、Redis 等外部依赖是否可连接

K8s 工作流程：
  Pod 启动
    │
    ├── Liveness Probe 开始（每隔 N 秒）
    │   └── 失败多次 → 重启 Pod
    │
    └── Readiness Probe 开始（每隔 N 秒）
        ├── 成功 → 加入 Service 接收流量
        └── 失败 → 从 Service 移除，不接收流量

不需要认证：健康检查端点必须是公开的，K8s 不会携带 JWT token。
"""

from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["健康检查"])


@router.get(
    "/live",
    summary="存活探针",
    description="检查应用进程是否存活（Liveness Probe）",
)
async def liveness() -> dict:
    """
    存活探针 - 只要进程在运行就返回 200

    K8s 配置示例：
    livenessProbe:
      httpGet:
        path: /api/v1/health/live
        port: 8000
      initialDelaySeconds: 10
      periodSeconds: 30
    """
    return {"status": "alive"}


@router.get(
    "/ready",
    summary="就绪探针",
    description="检查应用是否准备好接收流量（Readiness Probe）",
)
async def readiness() -> dict:
    """
    就绪探针 - 检查所有外部依赖是否可连接

    检查项：
    1. PostgreSQL 连接
    2. Redis 连接

    全部正常才返回 200，否则返回 503
    """
    checks: dict[str, str] = {}

    # 检查 PostgreSQL
    try:
        from sqlalchemy import text
        from app.database import async_session_factory
        async with async_session_factory() as session:
            await session.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception:
        checks["database"] = "error"

    # 检查 Redis（TODO: 在任务 8.1 实现 Redis 连接后启用）
    # try:
    #     await redis.ping()
    #     checks["redis"] = "ok"
    # except Exception:
    #     checks["redis"] = "error"
    checks["redis"] = "skipped"  # 暂未配置

    # 如果有任何检查失败，返回 503
    all_ok = all(v == "ok" or v == "skipped" for v in checks.values())

    if not all_ok:
        from fastapi.responses import JSONResponse
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "checks": checks},
        )

    return {"status": "ready", "checks": checks}
