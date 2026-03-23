"""
Prometheus 监控指标模块

将 Prometheus 指标采集集成到 FastAPI 应用中。

学习要点：
1. prometheus-fastapi-instrumentator 自动采集 HTTP 请求指标：
   - 请求总数（按路径、方法、状态码分组）
   - 请求耗时直方图（p50/p95/p99）
   - 正在处理的请求数

2. 自定义业务指标：
   - todos_created_total: Todo 创建总数
   - todos_completed_total: Todo 完成总数
   - active_users_gauge: 当前活跃用户数（有 token 未过期）

3. 指标端点：GET /metrics
   Prometheus 定期抓取此端点获取指标数据

指标类型说明：
┌──────────┬──────────────────────────────────────────┐
│ Counter   │ 只增不减的计数器（请求数、错误数）       │
│ Gauge     │ 可增可减的度量（活跃连接数、队列长度）   │
│ Histogram │ 观测值分布（请求延迟的 p50/p95/p99）     │
│ Summary   │ 类似 Histogram，客户端计算分位数         │
└──────────┴──────────────────────────────────────────┘
"""

from prometheus_client import Counter, Gauge
from prometheus_fastapi_instrumentator import Instrumentator

# ============================
# 自定义业务指标
# ============================

# Todo 创建计数器
todos_created_total = Counter(
    "todos_created_total",
    "Todo 创建总数",
    ["priority"],  # 按优先级分组：high, medium, low
)

# Todo 完成计数器
todos_completed_total = Counter(
    "todos_completed_total",
    "Todo 完成总数（状态变为 completed）",
)

# 用户注册计数器
users_registered_total = Counter(
    "users_registered_total",
    "用户注册总数",
)

# 当前活跃用户数（Gauge 类型，可增可减）
active_users_gauge = Gauge(
    "active_users_current",
    "当前活跃用户数（最近 15 分钟内有请求）",
)

# 缓存命中率
cache_hits_total = Counter(
    "cache_hits_total",
    "缓存命中总数",
    ["cache_type"],  # todo_list, user_profile
)

cache_misses_total = Counter(
    "cache_misses_total",
    "缓存未命中总数",
    ["cache_type"],
)


# ============================
# 初始化 Prometheus 指标采集器
# ============================
def setup_metrics(app):
    """
    配置 Prometheus 指标采集并挂载到 FastAPI 应用

    使用方式（在 main.py 中）：
        from app.core.metrics import setup_metrics
        setup_metrics(app)

    之后访问 GET /metrics 即可获取所有指标数据
    """
    # 创建 instrumentator 实例
    instrumentator = Instrumentator(
        should_group_status_codes=False,    # 不合并状态码（200 和 201 分开统计）
        should_ignore_untemplated=True,     # 忽略未定义路由的请求
        should_respect_env_var=False,       # 不受环境变量控制（总是启用）
        excluded_handlers=["/metrics"],     # 排除 metrics 端点自身
        env_var_name="ENABLE_METRICS",
    )

    # 添加默认的 HTTP 请求指标
    instrumentator.instrument(app)

    # 暴露 /metrics 端点
    instrumentator.expose(app, include_in_schema=True, tags=["监控"])
