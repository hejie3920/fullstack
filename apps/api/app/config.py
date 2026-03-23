"""
应用配置管理模块

使用 pydantic-settings 从环境变量读取配置。
所有配置项都可以通过环境变量或 .env 文件设置。

学习要点：
- pydantic-settings 会自动从环境变量读取值
- model_config 中的 env_file 指定 .env 文件路径
- 字段名自动映射环境变量名（大写 + 下划线）
- 可以用 @property 计算派生值（如完整的数据库 URL）
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    应用全局配置

    所有字段都对应一个环境变量，例如：
    - DATABASE_HOST → settings.database_host
    - JWT_SECRET → settings.jwt_secret
    """

    # ============================
    # 应用基础配置
    # ============================
    app_name: str = "企业级 TodoList API"
    app_version: str = "0.1.0"
    debug: bool = False  # 生产环境务必设为 False
    api_prefix: str = "/api/v1"  # API 路由前缀

    # ============================
    # 数据库配置 (PostgreSQL)
    # ============================
    database_host: str = "localhost"
    database_port: int = 5432
    database_user: str = "postgres"
    database_password: str = "postgres"
    database_name: str = "enterprise_todo"

    # 连接池配置（高并发关键参数）
    database_pool_size: int = 20       # 连接池大小（同时保持多少个数据库连接）
    database_max_overflow: int = 10    # 超出 pool_size 后最多额外创建多少连接
    database_pool_timeout: int = 30    # 从池中获取连接的超时时间（秒）

    @property
    def database_url(self) -> str:
        """
        构建完整的异步数据库连接 URL

        格式：postgresql+asyncpg://用户:密码@主机:端口/数据库名
        注意使用 asyncpg 驱动而非默认的 psycopg2
        """
        return (
            f"postgresql+asyncpg://{self.database_user}:{self.database_password}"
            f"@{self.database_host}:{self.database_port}/{self.database_name}"
        )

    @property
    def database_url_sync(self) -> str:
        """
        同步数据库连接 URL（Alembic 迁移使用）

        Alembic 默认使用同步模式执行迁移
        """
        return (
            f"postgresql://{self.database_user}:{self.database_password}"
            f"@{self.database_host}:{self.database_port}/{self.database_name}"
        )

    # ============================
    # Redis 配置
    # ============================
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: str = ""
    redis_db: int = 0  # Redis 数据库编号（0-15）

    @property
    def redis_url(self) -> str:
        """构建 Redis 连接 URL"""
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    # ============================
    # JWT 认证配置
    # ============================
    jwt_secret: str = "your-super-secret-key-change-in-production"  # 生产环境必须修改！
    jwt_algorithm: str = "HS256"  # 签名算法
    access_token_expire_minutes: int = 15     # Access Token 有效期（分钟）
    refresh_token_expire_days: int = 7        # Refresh Token 有效期（天）

    # ============================
    # CORS 跨域配置
    # ============================
    # 允许的前端域名列表（逗号分隔的字符串）
    cors_origins: str = "http://localhost:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        """将逗号分隔的字符串转换为列表"""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    # ============================
    # 限流配置
    # ============================
    rate_limit_per_minute: int = 100  # 每个用户每分钟最大请求数

    # ============================
    # 日志配置
    # ============================
    log_level: str = "INFO"  # 日志级别：DEBUG, INFO, WARNING, ERROR

    # ============================
    # pydantic-settings 配置
    # ============================
    model_config = SettingsConfigDict(
        env_file=".env",           # 从 .env 文件读取环境变量
        env_file_encoding="utf-8",
        case_sensitive=False,      # 环境变量名不区分大小写
    )


@lru_cache
def get_settings() -> Settings:
    """
    获取全局配置单例

    使用 @lru_cache 装饰器确保整个应用生命周期内只创建一个 Settings 实例。
    这是一个常见的单例模式实现方式。

    学习要点：
    - lru_cache 会缓存函数的返回值
    - 第一次调用时创建 Settings 实例（读取环境变量）
    - 后续调用直接返回缓存的实例
    """
    return Settings()
