## Context

这是一个从零搭建的企业级全栈学习项目。目标用户是一位熟悉 Node.js 和 Python 的前端工程师，希望通过构建一个完整的 TodoList 应用，系统学习后端开发、数据库、容器化、K8s 部署、CI/CD 和可观测性。

当前状态：空仓库，无既有代码。

技术约束：

- 前端：Next.js 14+（App Router），pnpm 管理
- 后端：FastAPI（Python），uv 管理依赖
- 数据库：PostgreSQL + SQLAlchemy 2.0 + Alembic
- 缓存：Redis
- 认证：JWT + Refresh Token
- 容器化：Docker + docker-compose
- 编排：Kubernetes + Helm
- CI/CD：GitHub Actions
- 监控：Prometheus + Grafana + structlog

## Goals / Non-Goals

**Goals:**

- 搭建一个可运行的企业级 Monorepo，包含前端、后端、共享包、基础设施配置
- 数据模型覆盖一对多、多对多、JSONB 等常见模式
- 实现完整的 JWT 认证流程（注册/登录/刷新/登出）
- Redis 缓存集成（Cache-Aside 模式、JWT 黑名单、限流）
- Docker 多阶段构建，docker-compose 一键启动开发环境
- K8s 完整部署（Deployment、Service、Ingress、HPA、Helm Chart）
- GitHub Actions CI/CD 自动化流水线
- Prometheus + Grafana 可观测性体系
- WebSocket 实时通信 + arq 后台任务队列
- 支撑 1000 QPS 的高并发设计（连接池、缓存、限流、HPA）

**Non-Goals:**

- 不追求精美的前端 UI（学习重心在后端和基础设施）
- 不实现复杂的业务逻辑（如工作流引擎、权限体系 RBAC）
- 不部署到真实云环境（用 Minikube/Kind 本地 K8s）
- 不实现微服务拆分（保持单体，但架构上为未来拆分做好准备）
- 不集成第三方 OAuth（如 Google/GitHub 登录）

## Decisions

### 1. Monorepo 结构：pnpm workspace + uv 混合管理

**选择**：前端用 pnpm workspace，后端用 uv 独立管理 Python 依赖

**替代方案**：

- Turborepo：增加构建编排能力但复杂度更高，学习项目不需要
- Nx：功能最强但太重，不适合这个规模
- 全 pnpm：无法管理 Python 依赖

**理由**：pnpm workspace 是前端 monorepo 事实标准；uv 是 Python 最新最快的包管理器，且与 pnpm 互不干扰。根级
`package.json` 的 scripts 统一调度两侧。

### 2. Python ORM：SQLAlchemy 2.0 + Alembic

**选择**：SQLAlchemy 2.0（新式 API）+ Alembic 迁移

**替代方案**：

- Tortoise ORM：Django 风格，更简单但生态小
- SQLModel：Pydantic + SQLAlchemy 的混合，但 2.0 支持还不完善
- 纯 asyncpg：性能最好但没有 ORM 便利性

**理由**：SQLAlchemy 是 Python 生态最强大的 ORM，2.0 版本原生支持 async。学习价值最高，企业应用广泛。Alembic 是数据库迁移的事实标准。

### 3. 异步架构：全链路 async

**选择**：FastAPI (async) + asyncpg (async DB driver) + aioredis (async Redis) + uvicorn (ASGI)

**理由**：1000
QPS 目标要求非阻塞 IO。FastAPI 原生 async，搭配 async 驱动实现全链路异步，单 worker 即可处理数百并发连接。

### 4. 认证方案：JWT + Refresh Token + Redis 黑名单

**选择**：

- Access Token (JWT, 15min TTL) 存 localStorage
- Refresh Token (JWT, 7d TTL) 存 httpOnly cookie
- 登出时将 token 加入 Redis 黑名单

**替代方案**：

- Session：传统方案，不适合无状态水平扩展
- Auth0/Clerk 等第三方：不利于学习

**理由**：JWT 是最通用的无状态认证方案，结合 Redis 黑名单解决登出问题，是企业级标配。

### 5. 缓存策略：Cache-Aside + Redis

**选择**：

- Todo 列表缓存：Cache-Aside 模式，TTL 30s
- 用户信息缓存：Cache-Aside 模式，TTL 5min
- JWT 黑名单：Redis SET，TTL = token 剩余有效期
- API 限流：Redis INCR + EXPIRE（滑动窗口）

**理由**：Cache-Aside 是最通用的缓存模式，适合读多写少的 Todo 场景。写操作时主动失效缓存。

### 6. 项目分层架构

**选择**：三层架构（Router → Service → Repository/ORM）

```
┌──────────────────────────────────────┐
│  Router 层 (api/v1/*.py)              │ ← 请求验证、路由、响应格式
├──────────────────────────────────────┤
│  Service 层 (services/*.py)           │ ← 业务逻辑、缓存策略、事务
├──────────────────────────────────────┤
│  Model 层 (models/*.py)              │ ← SQLAlchemy 模型、数据库操作
├──────────────────────────────────────┤
│  Schema 层 (schemas/*.py)            │ ← Pydantic 输入/输出验证
└──────────────────────────────────────┘
```

**理由**：清晰的关注点分离，便于测试和维护。Router 不包含业务逻辑，Service 不直接处理 HTTP。

### 7. Docker 镜像策略：多阶段构建

**选择**：

- API：`python:3.12-slim` 基础镜像，多阶段构建（builder → runner）
- Web：`node:20-alpine` 基础镜像，多阶段构建（deps → builder → runner）

**理由**：多阶段构建大幅减小镜像体积（API ~150MB，Web ~100MB），且不包含构建工具链。

### 8. K8s 部署架构

**选择**：

- API：Deployment（3 replicas）+ HPA（CPU > 70% 扩容，max 10）
- Web：Deployment（2 replicas）
- PostgreSQL：StatefulSet（单节点，学习用）
- Redis：Deployment（单节点）
- Ingress：Nginx Ingress Controller

**理由**：Deployment 用于无状态服务，StatefulSet 用于有状态数据库。HPA 实现自动伸缩。

### 9. 消息队列：arq（基于 Redis）

**选择**：arq（async Redis-based job queue）

**替代方案**：

- Celery：最成熟但重，需要额外 broker
- Dramatiq：轻量但社区较小

**理由**：arq 原生 async，基于 Redis（已有），零额外依赖，与 FastAPI 异步架构完美契合。

### 10. 日志方案：structlog

**选择**：structlog（结构化日志）+ JSON 输出格式

**替代方案**：

- loguru：更简单但不适合生产级结构化日志
- Python logging：标准库但配置繁琐

**理由**：structlog 输出 JSON 格式日志，方便 Prometheus/Grafana/ELK 等工具采集和查询。

## Risks / Trade-offs

- **[混合语言 Monorepo 复杂度]** → 用根级 Makefile/scripts 统一命令，docker-compose 屏蔽环境差异
- **[SQLAlchemy 学习曲线]** → 2.0 API 更 Pythonic，搭配官方教程循序渐进
- **[本地 K8s 资源消耗]** → Minikube 至少需要 4GB RAM，建议 8GB+。可先用 docker-compose 开发，K8s 仅部署验证
- **[1000 QPS 在本地难以真实验证]** → 使用 k6/Artillery 压测工具模拟，关注架构设计是否正确而非绝对数值
- **[全链路 async 调试困难]** → structlog 记录完整请求链路，IDE 断点调试支持 async
- **[PostgreSQL 单节点不支持高可用]** → 学习项目可接受，生产环境需要 PG HA 方案（Patroni/Crunchy）
