# 📝 企业级 TodoList - 全栈学习项目

> 从 0 到 1 搭建企业级全栈应用，覆盖后端、数据库、容器化、K8s 部署、CI/CD 和可观测性。

## 技术栈

| 层级         | 技术                    | 说明                       |
| ------------ | ----------------------- | -------------------------- |
| **前端**     | Next.js 14+             | React 全栈框架，App Router |
| **后端**     | FastAPI                 | Python 异步 Web 框架       |
| **数据库**   | PostgreSQL              | 关系型数据库               |
| **ORM**      | SQLAlchemy 2.0          | Python 最强 ORM，异步模式  |
| **迁移**     | Alembic                 | 数据库版本管理             |
| **缓存**     | Redis                   | 缓存 + 消息队列            |
| **认证**     | JWT + Refresh Token     | 无状态认证方案             |
| **容器**     | Docker + docker-compose | 容器化部署                 |
| **编排**     | Kubernetes + Helm       | 容器编排 + 包管理          |
| **CI/CD**    | GitHub Actions          | 自动化流水线               |
| **监控**     | Prometheus + Grafana    | 指标采集 + 可视化          |
| **日志**     | structlog               | 结构化 JSON 日志           |
| **任务队列** | arq                     | 基于 Redis 的异步任务      |

## 项目结构

```
enterprise-todo/
├── apps/
│   ├── api/              # FastAPI 后端 (Python)
│   └── web/              # Next.js 前端 (TypeScript)
├── packages/
│   └── shared/           # 前后端共享类型和验证
├── infra/
│   ├── docker/           # Docker 和 docker-compose 配置
│   ├── k8s/              # Kubernetes 原始 manifest
│   ├── helm/             # Helm Chart
│   └── monitoring/       # Prometheus + Grafana 配置
├── scripts/              # 工具脚本
├── docs/                 # 学习笔记
└── .github/workflows/    # CI/CD 流水线
```

## 快速开始

### 前置条件

- Node.js >= 20
- pnpm >= 9
- Python >= 3.12
- uv (Python 包管理器)
- Docker + Docker Compose
- (可选) Minikube / Kind (K8s 本地开发)

### 安装依赖

```bash
# 前端依赖
pnpm install

# 后端依赖
cd apps/api && uv sync
```

### 启动开发环境

```bash
# 方式一：docker-compose 一键启动（推荐）
docker-compose -f infra/docker/docker-compose.yml up

# 方式二：分别启动
pnpm dev          # 同时启动前端和后端
pnpm dev:web      # 仅启动前端 (localhost:3000)
pnpm dev:api      # 仅启动后端 (localhost:8000)
```

### 常用命令

```bash
pnpm lint         # 运行所有 linter
pnpm test         # 运行所有测试
pnpm build        # 构建前端
pnpm format       # 格式化代码
```

## 学习路线

- **Phase 1** (2-3 周): 后端基础 - NestJS/FastAPI + 数据库 + Redis
- **Phase 2** (2-3 周): 容器化 - Docker + docker-compose
- **Phase 3** (3-4 周): Kubernetes - K8s 部署 + HPA + Helm
- **Phase 4** (2 周): CI/CD + 可观测性
- **Phase 5** (持续): 进阶 - 消息队列、WebSocket、性能优化

## 许可证

MIT
