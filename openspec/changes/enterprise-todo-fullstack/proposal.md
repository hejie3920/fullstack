## Why

作为前端工程师（熟悉 Node.js +
Python），需要一个从 0 到 1 的企业级全栈学习项目，覆盖后端开发、数据库、容器化、Kubernetes 部署、CI/CD 和可观测性。通过构建一个"麻雀虽小五脏俱全"的 TodoList 应用，系统性掌握企业级全栈开发能力，目标支撑 1000
QPS 高并发。

## What Changes

这是一个全新的 Monorepo 项目，从零搭建，包含以下内容：

- **新建 Monorepo 骨架**：pnpm workspace（前端）+ uv（Python 后端），统一的开发脚本和配置
- **新建 Next.js 前端应用** (`apps/web`)：用户认证页面、TodoList 仪表盘、实时同步 UI
- **新建 FastAPI 后端应用** (`apps/api`)：RESTful API、JWT 认证、WebSocket 网关
- **新建共享类型包** (`packages/shared`)：前端 TypeScript 类型定义和 Zod 验证 schema
- **新建数据库层**：PostgreSQL + SQLAlchemy 2.0 + Alembic 迁移，含 User/Todo/Tag/ActivityLog 模型
- **新建 Redis 缓存层**：Todo 列表缓存、JWT 黑名单、限流计数
- **新建 Docker 容器化**：多阶段构建 Dockerfile、docker-compose 本地开发环境
- **新建 Kubernetes 部署配置**：Deployment、Service、Ingress、HPA、ConfigMap/Secret
- **新建 Helm Chart**：模板化 K8s 部署，支持多环境
- **新建 CI/CD 流水线**：GitHub Actions 自动化构建、测试、部署
- **新建可观测性**：Prometheus 指标采集、Grafana 仪表盘、structlog 结构化日志、告警配置
- **新建后台任务**：arq 异步队列（Todo 到期提醒等）
- **新建 WebSocket 实时通信**：多端 Todo 实时同步

## Capabilities

### New Capabilities

- `monorepo-scaffold`: Monorepo 项目骨架搭建，包括 pnpm workspace 配置、uv Python 项目配置、根级脚本和工具链
- `user-auth`: 用户认证系统，包括注册、登录、JWT + Refresh Token、登出（Redis 黑名单）、密码哈希
- `todo-crud`: Todo 核心 CRUD 功能，包括创建、读取、更新、删除、状态变更、分页/过滤/排序
- `tag-management`: 标签管理系统，包括标签 CRUD 和 Todo-Tag 多对多关联
- `activity-log`: 操作审计日志，记录 Todo 变更历史，使用 PostgreSQL JSONB 存储变更详情
- `redis-caching`: Redis 缓存策略，包括 Todo 列表缓存（Cache-Aside）、JWT 黑名单、API 限流
- `database-schema`: 数据库模型设计和迁移管理，SQLAlchemy 2.0 模型定义 + Alembic 迁移
- `docker-containerization`: Docker 容器化，包括多阶段构建、docker-compose 开发环境、镜像优化
- `k8s-deployment`: Kubernetes 部署配置，包括 Deployment、Service、Ingress、HPA 自动伸缩、Helm Chart
- `cicd-pipeline`: GitHub Actions CI/CD 流水线，自动化 lint、测试、构建镜像、部署
- `observability`: 可观测性体系，包括 Prometheus 指标、Grafana 仪表盘、structlog 日志、告警
- `realtime-sync`: WebSocket 实时通信，多端 Todo 同步
- `background-jobs`: 后台异步任务队列（arq），处理 Todo 到期提醒等异步操作
- `frontend-app`: Next.js 前端应用，包括认证页面、TodoList 仪表盘、API 客户端

### Modified Capabilities

（无，这是全新项目）

## Impact

- **代码**：全新 Monorepo，涉及 TypeScript（前端）和 Python（后端）两种语言
- **API**：全新 RESTful API（约 15 个端点）+ WebSocket 端点
- **依赖**：FastAPI、SQLAlchemy 2.0、Alembic、Pydantic v2、Redis、Next.js 14+、pnpm、uv
- **基础设施**：PostgreSQL、Redis、Docker、Kubernetes、Helm、Prometheus、Grafana
- **CI/CD**：GitHub Actions workflow 文件
- **外部系统**：容器镜像仓库（Docker Hub / GHCR）、K8s 集群（Minikube 本地 / 云端）
