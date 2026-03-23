# 企业级 TodoList API

基于 FastAPI 的企业级 TodoList 后端服务。

## 技术栈

- **框架**: FastAPI (异步 Web 框架)
- **ORM**: SQLAlchemy 2.0 (异步模式)
- **数据库**: PostgreSQL (asyncpg 驱动)
- **缓存**: Redis (redis.asyncio)
- **认证**: JWT + Refresh Token
- **迁移**: Alembic
- **日志**: structlog (结构化 JSON 日志)
- **监控**: Prometheus
- **任务队列**: arq (基于 Redis 的异步队列)

## 开发

```bash
# 安装依赖
uv sync

# 启动开发服务器（自动热重载）
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 运行测试
uv run pytest

# 代码检查
uv run ruff check .

# 代码格式化
uv run ruff format .
```
