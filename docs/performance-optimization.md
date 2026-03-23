# 性能优化指南

> 本文档记录了项目中的性能优化策略和最佳实践，目标是达成 **1000 QPS、p95 < 200ms** 的性能目标。

## 1. 后端性能优化

### 1.1 数据库优化

#### 索引策略

```sql
-- 复合索引：覆盖最常见的查询模式（按用户 + 状态 + 创建时间）
CREATE INDEX ix_todos_user_status_created
  ON todos (user_id, status, created_at DESC);

-- 全文搜索索引：加速标题搜索
CREATE INDEX ix_todos_title_gin
  ON todos USING gin (to_tsvector('simple', title));
```

**学习要点**：

- 索引应该根据实际查询模式设计（WHERE 子句 + ORDER BY）
- 复合索引的列顺序很重要：等值查询的列放前面，范围查询的列放后面
- GIN 索引适合全文搜索，B-Tree 索引适合等值/范围查询

#### 连接池配置

```python
# SQLAlchemy 异步连接池配置
engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,          # 连接池保持 20 个常驻连接
    max_overflow=30,       # 高峰时最多再创建 30 个临时连接
    pool_timeout=30,       # 获取连接超时（秒）
    pool_recycle=3600,     # 每小时回收连接（防止数据库主动断开）
    pool_pre_ping=True,    # 每次使用前检测连接是否存活
)
```

**计算公式**：

- 每个 uvicorn worker 持有独立的连接池
- 总连接数 = worker_count × (pool_size + max_overflow)
- 4 个 worker × 50 = 200 个最大数据库连接

### 1.2 缓存策略 (Cache-Aside)

```
读请求流程：
  Client -> API -> 查 Redis -> 命中？返回缓存 : 查 DB -> 写入 Redis -> 返回

写请求流程：
  Client -> API -> 写 DB -> 删除 Redis 缓存 -> 返回
```

**缓存失效策略**：

- **主动失效**：所有写操作（CREATE/UPDATE/DELETE）后立即清除相关缓存
- **TTL 兜底**：所有缓存设置 5 分钟 TTL，即使主动失效失败也能自动过期
- **防击穿**：使用 `singleflight` 模式，同一时间只允许一个请求回源

```python
# 缓存键设计
cache_key = f"todos:user:{user_id}:page:{page}:status:{status}"

# 失效时删除用户的所有 Todo 缓存
pattern = f"todos:user:{user_id}:*"
```

### 1.3 异步架构

```
请求处理链路（全链路异步）：
  uvicorn (ASGI) -> FastAPI (async def) -> SQLAlchemy (asyncpg) -> PostgreSQL
                                        -> aioredis -> Redis
```

**关键点**：

- 使用 `asyncpg` 而非 `psycopg2`，避免阻塞事件循环
- Redis 操作使用 `aioredis` 异步客户端
- CPU 密集型任务交给 `arq` 后台 Worker 处理

### 1.4 API 响应优化

```python
# 分页查询：避免 SELECT *
query = (
    select(Todo)
    .options(selectinload(Todo.tags))  # 预加载关联数据，避免 N+1
    .where(Todo.user_id == user_id)
    .order_by(Todo.created_at.desc())
    .offset(skip)
    .limit(limit)
)
```

**N+1 问题**：

- ❌ 查 20 条 Todo → 再逐条查标签 = 21 次 SQL
- ✅ 使用 `selectinload` → 2 次 SQL（Todo 列表 + 标签批量查询）

## 2. 前端性能优化

### 2.1 请求优化

```typescript
// 乐观更新（Optimistic Update）
// 先更新 UI → 再发请求 → 失败则回滚
toggleTodoStatus: async (id, status) => {
    // 1. 立即更新 UI
    set((state) => ({
        todos: state.todos.map((t) => (t.id === id ? { ...t, status } : t)),
    }));

    try {
        // 2. 发送请求
        await api.updateTodoStatus(id, { status });
    } catch {
        // 3. 失败回滚
        await get().fetchTodos();
    }
};
```

### 2.2 渲染优化

- **分页加载**：每次只渲染 20 条，避免大列表卡顿
- **条件渲染**：空状态、加载状态、数据状态使用不同组件
- **CSS 动画**：使用 `transform` 和 `opacity` 触发 GPU 加速

### 2.3 WebSocket 长连接

```typescript
// 指数退避重连：避免断线后所有客户端同时重连（雪崩效应）
delay = min((baseDelay * 2) ^ attempt, maxDelay) + random_jitter;

// 示例：
// 第 1 次：~1s
// 第 2 次：~2s
// 第 3 次：~4s
// 第 4 次：~8s
// ...
// 最大：30s
```

## 3. 基础设施优化

### 3.1 Kubernetes HPA 自动扩缩容

```yaml
metrics:
    - type: Resource
      resource:
          name: cpu
          target:
              type: Utilization
              averageUtilization: 70 # CPU 超过 70% 时扩容
minReplicas: 2 # 最少 2 个 Pod（保证高可用）
maxReplicas: 10 # 最多 10 个 Pod
```

### 3.2 连接复用

```
Client → Ingress (Keep-Alive) → Service → Pod
```

- Ingress 层开启 Keep-Alive，复用 TCP 连接
- 服务间通信使用 Cluster IP，走内网无需 TLS

### 3.3 资源限制

```yaml
resources:
    requests: # Kubernetes 调度依据
        cpu: 200m # 0.2 核
        memory: 256Mi # 256MB
    limits: # 硬性上限
        cpu: 1000m # 1 核
        memory: 512Mi # 512MB
```

## 4. 压测目标与结果对照

| 指标       | 目标       | 说明                    |
| ---------- | ---------- | ----------------------- |
| 吞吐量     | ≥ 1000 QPS | 列表查询 + 创建混合场景 |
| P95 延迟   | < 200ms    | 含缓存命中场景          |
| P99 延迟   | < 500ms    | 允许少量长尾请求        |
| 错误率     | < 1%       | HTTP 5xx 比例           |
| CPU 使用率 | < 70%      | 触发 HPA 扩容的阈值     |

## 5. 监控告警

| 告警规则     | 阈值                | 说明                 |
| ------------ | ------------------- | -------------------- |
| API 错误率   | > 5% 持续 5 分钟    | 可能出现服务异常     |
| P95 延迟     | > 500ms 持续 5 分钟 | 需要排查慢查询       |
| Pod 重启     | > 3 次/10 分钟      | 可能有 OOM 或崩溃    |
| Redis 命中率 | < 80%               | 缓存策略可能需要调整 |
