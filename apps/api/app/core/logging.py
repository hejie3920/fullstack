"""
结构化日志配置模块

使用 structlog 输出 JSON 格式的日志，便于生产环境中
使用 ELK (Elasticsearch + Logstash + Kibana) 或 Loki 等日志系统收集和分析。

学习要点：
1. 结构化日志 vs 传统日志：
   传统日志: "2024-01-01 User 123 logged in from 192.168.1.1"
   结构化日志: {"timestamp": "2024-01-01", "user_id": 123, "action": "login", "ip": "192.168.1.1"}
   结构化日志更易于机器解析、搜索和聚合分析。

2. structlog 处理链（Pipeline）：
   日志消息 → 添加时间戳 → 添加日志级别 → 添加 request_id → JSON 序列化 → 输出

3. 请求上下文绑定（Context Binding）：
   每个请求绑定一个 request_id，同一请求的所有日志都带有相同的 request_id，
   方便在海量日志中追踪一个请求的完整链路。

配置概览：
┌─────────────────────────────────────────────────┐
│              structlog Pipeline                  │
│                                                  │
│  日志调用 → context_class (dict)                  │
│         → add_log_level（添加 level 字段）        │
│         → TimeStamper（添加 ISO8601 时间戳）      │
│         → StackInfoRenderer（异常堆栈）           │
│         → JSONRenderer（输出 JSON 字符串）        │
└─────────────────────────────────────────────────┘
"""

import logging
import sys

import structlog

from app.config import get_settings

# 获取配置
settings = get_settings()


def setup_logging() -> None:
    """
    初始化结构化日志系统

    在应用启动时调用一次（main.py 的 lifespan 中）

    配置说明：
    - 开发环境：彩色控制台输出，方便调试
    - 生产环境：JSON 格式输出，方便日志收集系统解析
    """
    # 根据环境选择渲染器
    if settings.debug:
        # 开发环境：使用彩色控制台渲染器（人类友好）
        renderer = structlog.dev.ConsoleRenderer(colors=True)
    else:
        # 生产环境：使用 JSON 渲染器（机器友好）
        renderer = structlog.processors.JSONRenderer(
            ensure_ascii=False,  # 支持中文等非 ASCII 字符
        )

    # 配置 structlog 处理链
    structlog.configure(
        processors=[
            # --- 预处理阶段 ---
            # 过滤低于设定级别的日志
            structlog.stdlib.filter_by_level,
            # 添加日志级别字段（INFO, WARNING, ERROR 等）
            structlog.stdlib.add_log_level,
            # 添加调用者信息（模块名、函数名、行号）
            structlog.stdlib.add_logger_name,
            # 添加 ISO8601 格式时间戳
            structlog.processors.TimeStamper(fmt="iso"),
            # 处理异常堆栈信息
            structlog.processors.StackInfoRenderer(),
            # 格式化异常信息（美化 traceback）
            structlog.processors.format_exc_info,
            # 将事件字典中的 Unicode 解码
            structlog.processors.UnicodeDecoder(),
            # --- 渲染阶段 ---
            renderer,
        ],
        # 日志上下文使用字典存储
        context_class=dict,
        # 使用标准库的日志工厂
        logger_factory=structlog.stdlib.LoggerFactory(),
        # 使用标准库的日志包装器
        wrapper_class=structlog.stdlib.BoundLogger,
        # 是否缓存日志器（生产环境应为 True）
        cache_logger_on_first_use=not settings.debug,
    )

    # 配置 Python 标准库 logging
    # 让 uvicorn 和 SQLAlchemy 的日志也走 structlog 处理链
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
    )

    # 降低第三方库的日志级别，避免干扰
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.DEBUG if settings.debug else logging.WARNING
    )


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    """
    获取 structlog 日志器

    使用方式：
        from app.core.logging import get_logger
        logger = get_logger(__name__)

        # 基本日志
        logger.info("用户登录成功", user_id="123", ip="192.168.1.1")

        # 绑定上下文（后续日志自动携带）
        log = logger.bind(request_id="abc-123")
        log.info("处理请求")     # 自动包含 request_id
        log.info("查询数据库")   # 自动包含 request_id

        # 异常日志
        try:
            ...
        except Exception:
            logger.exception("发生异常", user_id="123")

    参数：
        name: 日志器名称（通常传 __name__ 代表当前模块）

    返回：
        绑定了上下文的日志器实例
    """
    return structlog.get_logger(name)
