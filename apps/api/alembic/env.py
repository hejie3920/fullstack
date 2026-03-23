"""
Alembic 环境配置

这是 Alembic 迁移的核心配置文件，告诉 Alembic：
1. 去哪里找数据库连接信息
2. 去哪里找 SQLAlchemy 模型（用于自动生成迁移）
3. 如何执行迁移（同步还是异步）

学习要点：
- target_metadata：指向我们的 ORM Base.metadata
  Alembic 通过对比 metadata 和实际数据库结构来生成迁移
- run_migrations_online：在线模式，连接真实数据库执行迁移
- autogenerate：自动检测模型变更，生成迁移脚本

使用流程：
1. 修改 models/ 中的模型
2. 运行 alembic revision --autogenerate -m "描述"
3. 检查生成的迁移文件
4. 运行 alembic upgrade head 应用到数据库
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.config import get_settings

# 获取配置
settings = get_settings()

# --- Alembic Config 对象 ---
# 提供对 alembic.ini 中配置值的访问
config = context.config

# 用环境变量中的数据库 URL 覆盖 alembic.ini 中的配置
# 这样就不需要在 alembic.ini 中硬编码数据库密码
config.set_main_option("sqlalchemy.url", settings.database_url_sync)

# 配置日志
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# --- 导入所有模型 ---
# 重要！必须导入所有模型，Alembic 才能检测到它们
from app.database import Base  # noqa: E402
from app.models import User, Todo, Tag, TodoTag, ActivityLog  # noqa: E402, F401

# 告诉 Alembic 用哪个 metadata 来检测变更
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    离线模式：生成 SQL 脚本但不执行

    适用场景：
    - DBA 需要审核 SQL 再手动执行
    - 无法直接连接数据库的环境
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    在线模式：连接数据库并直接执行迁移

    这是最常用的模式。
    注意：这里使用同步连接（非 async），因为 Alembic 迁移本身不需要异步。
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,  # 迁移时不需要连接池
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            # 以下参数优化 autogenerate 的行为
            compare_type=True,       # 检测列类型变更
            compare_server_default=True,  # 检测默认值变更
        )

        with context.begin_transaction():
            context.run_migrations()


# 根据运行模式选择执行方式
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
