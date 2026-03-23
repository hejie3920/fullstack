"""
后台任务定义 - 基于 arq（异步任务队列）

学习要点：
1. arq 是基于 Redis 的轻量级异步任务队列
   - 类似 Celery，但更轻量、原生支持 async/await
   - 适合 FastAPI 等异步框架
2. 任务类型：
   - 定时任务（cron_jobs）：定期执行，如日志清理
   - 即时任务（enqueue）：由业务逻辑触发，如发送提醒
3. Worker 独立于 API 进程运行，不阻塞 API 请求

架构：
  API Server ──入队──→ Redis Queue ──出队──→ arq Worker
                                              ├── 提醒任务
                                              └── 清理任务

启动 Worker：
  cd apps/api
  uv run arq app.workers.tasks.WorkerSettings
"""

from datetime import UTC, datetime, timedelta

from arq import cron
from arq.connections import RedisSettings

from app.config import get_settings

settings = get_settings()


# ============================
# 任务1：Todo 截止日期提醒
# ============================
async def check_due_reminders(ctx: dict) -> None:
    """
    检查即将到期的 Todo 并发送提醒

    学习要点：
    - 这个任务可以通过 API 主动入队，也可以定时运行
    - ctx 是 arq 传入的上下文字典，包含 Redis 连接等
    - 实际生产中会发送邮件/推送通知，这里只打印日志

    执行逻辑：
    1. 查询所有 due_date 在未来 24 小时内的未完成 Todo
    2. 对每个 Todo 的所有者发送提醒
    """
    print(f"[{datetime.now(UTC)}] 执行截止日期提醒检查...")

    # 在 worker 中创建独立的数据库会话
    from sqlalchemy import select

    from app.database import async_session_factory
    from app.models.todo import Todo, TodoStatus

    now = datetime.now(UTC)
    tomorrow = now + timedelta(hours=24)

    async with async_session_factory() as db:
        # 查询即将到期的 Todo
        result = await db.execute(
            select(Todo).where(
                Todo.due_date.between(now, tomorrow),
                Todo.status != TodoStatus.COMPLETED,
            )
        )
        due_todos = result.scalars().all()

        for todo in due_todos:
            hours_left = (todo.due_date - now).total_seconds() / 3600
            print(
                f"  📅 提醒: '{todo.title}' 将在 {hours_left:.1f} 小时后到期 "
                f"(用户: {todo.user_id})"
            )
            # TODO: 实际生产中集成邮件/推送通知服务

    print(f"  ✅ 检查完成，发现 {len(due_todos)} 个即将到期的 Todo")


# ============================
# 任务2：活动日志清理
# ============================
async def cleanup_old_activity_logs(ctx: dict) -> None:
    """
    清理 90 天前的活动日志

    学习要点：
    - 定时清理旧数据是数据库运维的常见操作
    - 防止表无限膨胀导致查询变慢
    - 使用 DELETE ... WHERE ... 批量删除

    执行频率：每天凌晨 3 点执行一次（通过 cron_jobs 配置）
    """
    print(f"[{datetime.now(UTC)}] 执行活动日志清理...")

    from sqlalchemy import delete

    from app.database import async_session_factory
    from app.models.todo import ActivityLog

    cutoff_date = datetime.now(UTC) - timedelta(days=90)

    async with async_session_factory() as db:
        result = await db.execute(
            delete(ActivityLog).where(ActivityLog.created_at < cutoff_date)
        )
        deleted_count = result.rowcount
        await db.commit()

    print(f"  ✅ 清理完成，删除了 {deleted_count} 条 90 天前的活动日志")


# ============================
# arq Worker 配置
# ============================
class WorkerSettings:
    """
    arq Worker 配置类

    arq 会读取这个类来配置 Worker 的行为。

    学习要点：
    - functions: 注册可以被入队执行的任务函数
    - cron_jobs: 定时任务配置（类似 Linux crontab）
    - redis_settings: Redis 连接配置
    - max_jobs: 最大并发任务数
    - job_timeout: 单个任务的超时时间
    """

    # 注册的任务函数（可以通过 API 入队触发）
    functions = [
        check_due_reminders,
        cleanup_old_activity_logs,
    ]

    # 定时任务（cron 表达式）
    cron_jobs = [
        # 每小时检查一次截止日期提醒
        cron(check_due_reminders, hour=None, minute=0),  # 每小时整点
        # 每天凌晨 3 点清理旧日志
        cron(cleanup_old_activity_logs, hour=3, minute=0),
    ]

    # Redis 连接配置
    redis_settings = RedisSettings(
        host=settings.redis_host,
        port=settings.redis_port,
        password=settings.redis_password or None,
        database=settings.redis_db,
    )

    # Worker 行为配置
    max_jobs = 10          # 最大并发任务数
    job_timeout = 300      # 单个任务超时时间（秒）
    keep_result = 3600     # 任务结果保留时间（秒）
    retry_jobs = True      # 失败后是否重试
    max_tries = 3          # 最大重试次数
