"""
开发环境种子数据脚本

用于向数据库填充示例数据，方便开发和测试。

使用方式：
  cd apps/api
  uv run python -m scripts.seed

学习要点：
1. 种子数据脚本用于初始化开发环境，确保团队成员有一致的测试数据
2. 使用异步数据库操作（与生产代码保持一致）
3. 脚本具有幂等性：重复运行不会产生重复数据（通过检查邮箱唯一性）
4. 密码使用 bcrypt 哈希存储，与真实注册流程一致

种子数据包含：
- 2 个测试用户（admin@test.com / user@test.com）
- 6 个预定义标签（工作、学习、生活等）
- 10 个示例 Todo（不同状态和优先级）
- Todo 与标签的关联关系
"""

import asyncio
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# 注意：这里需要从 app 模块导入，因此必须在 apps/api/ 目录下运行
from app.core.security import hash_password
from app.database import async_session_factory
from app.models.todo import (
    ActivityAction,
    ActivityLog,
    Tag,
    Todo,
    TodoPriority,
    TodoStatus,
    TodoTag,
)
from app.models.user import User


# ============================
# 种子数据定义
# ============================

# 测试用户数据（密码统一为 "password123"）
SEED_USERS = [
    {
        "email": "admin@test.com",
        "password": "password123",
        "name": "管理员",
    },
    {
        "email": "user@test.com",
        "password": "password123",
        "name": "测试用户",
    },
]

# 预定义标签（每个用户都会创建这些标签）
SEED_TAGS = [
    {"name": "工作", "color": "#FF6B6B"},
    {"name": "学习", "color": "#4ECDC4"},
    {"name": "生活", "color": "#45B7D1"},
    {"name": "紧急", "color": "#FF4757"},
    {"name": "长期", "color": "#A29BFE"},
    {"name": "灵感", "color": "#FECA57"},
]

# 示例 Todo 数据（给第一个用户创建）
SEED_TODOS = [
    {
        "title": "搭建 FastAPI 后端项目",
        "description": "使用 FastAPI + SQLAlchemy + Redis 搭建企业级后端 API",
        "priority": "high",
        "status": "completed",
        "tag_names": ["工作", "学习"],
    },
    {
        "title": "学习 SQLAlchemy 2.0 ORM",
        "description": "掌握 async 模式下的 CRUD 操作、关系映射和查询优化",
        "priority": "high",
        "status": "in_progress",
        "tag_names": ["学习"],
    },
    {
        "title": "实现 JWT 认证系统",
        "description": "包括注册、登录、刷新 Token、登出和黑名单机制",
        "priority": "high",
        "status": "completed",
        "tag_names": ["工作"],
    },
    {
        "title": "配置 Docker 容器化",
        "description": "编写 Dockerfile 和 docker-compose，实现一键启动开发环境",
        "priority": "medium",
        "status": "completed",
        "tag_names": ["工作"],
    },
    {
        "title": "学习 Kubernetes 基础",
        "description": "理解 Pod、Deployment、Service、Ingress 等核心概念",
        "priority": "medium",
        "status": "pending",
        "tag_names": ["学习", "长期"],
        "due_days": 14,  # 14天后截止
    },
    {
        "title": "编写单元测试",
        "description": "使用 pytest 为认证、Todo CRUD、标签管理编写测试用例",
        "priority": "medium",
        "status": "pending",
        "tag_names": ["工作"],
        "due_days": 7,
    },
    {
        "title": "买菜做饭",
        "description": "周末去超市买菜，尝试做一道新菜",
        "priority": "low",
        "status": "pending",
        "tag_names": ["生活"],
        "due_days": 2,
    },
    {
        "title": "整理技术笔记",
        "description": "把学习 FastAPI 和 SQLAlchemy 的心得整理成博客",
        "priority": "low",
        "status": "pending",
        "tag_names": ["学习", "灵感"],
        "due_days": 30,
    },
    {
        "title": "修复限流中间件 Bug",
        "description": "当 Redis 连接断开时，限流应该降级而不是报错",
        "priority": "high",
        "status": "completed",
        "tag_names": ["工作", "紧急"],
    },
    {
        "title": "阅读《设计数据密集型应用》第五章",
        "description": "关于复制和分区的内容，对理解分布式数据库很重要",
        "priority": "medium",
        "status": "in_progress",
        "tag_names": ["学习", "长期"],
        "due_days": 21,
    },
]


# ============================
# 种子数据填充逻辑
# ============================

async def seed_users(db: AsyncSession) -> list[User]:
    """
    创建测试用户

    幂等操作：如果用户已存在（通过邮箱判断），则跳过创建。
    """
    users = []
    for user_data in SEED_USERS:
        # 检查是否已存在
        result = await db.execute(
            select(User).where(User.email == user_data["email"])
        )
        existing = result.scalar_one_or_none()

        if existing:
            print(f"  ⏩ 用户已存在，跳过: {user_data['email']}")
            users.append(existing)
        else:
            user = User(
                email=user_data["email"],
                password_hash=hash_password(user_data["password"]),
                name=user_data["name"],
            )
            db.add(user)
            await db.flush()
            users.append(user)
            print(f"  ✅ 创建用户: {user_data['email']} (密码: {user_data['password']})")

    return users


async def seed_tags(db: AsyncSession, user: User) -> dict[str, Tag]:
    """
    创建预定义标签

    返回标签名到标签对象的映射（方便后续关联 Todo）
    """
    tag_map = {}
    for tag_data in SEED_TAGS:
        # 检查是否已存在
        result = await db.execute(
            select(Tag).where(Tag.user_id == user.id, Tag.name == tag_data["name"])
        )
        existing = result.scalar_one_or_none()

        if existing:
            tag_map[tag_data["name"]] = existing
        else:
            tag = Tag(
                name=tag_data["name"],
                color=tag_data["color"],
                user_id=user.id,
            )
            db.add(tag)
            await db.flush()
            tag_map[tag_data["name"]] = tag
            print(f"  ✅ 创建标签: {tag_data['name']} ({tag_data['color']})")

    return tag_map


async def seed_todos(
    db: AsyncSession,
    user: User,
    tag_map: dict[str, Tag],
) -> None:
    """
    创建示例 Todo 及关联标签

    包含不同状态和优先级的 Todo，模拟真实使用场景。
    """
    # 检查该用户是否已有 Todo（避免重复创建）
    result = await db.execute(
        select(Todo).where(Todo.user_id == user.id).limit(1)
    )
    if result.scalar_one_or_none():
        print(f"  ⏩ 用户 {user.email} 已有 Todo 数据，跳过")
        return

    for todo_data in SEED_TODOS:
        # 计算截止日期
        due_date = None
        if "due_days" in todo_data:
            due_date = datetime.now(UTC) + timedelta(days=todo_data["due_days"])

        # 创建 Todo
        todo = Todo(
            title=todo_data["title"],
            description=todo_data["description"],
            priority=TodoPriority(todo_data["priority"]),
            status=TodoStatus(todo_data["status"]),
            user_id=user.id,
            due_date=due_date,
        )
        db.add(todo)
        await db.flush()  # 生成 todo.id

        # 关联标签
        for tag_name in todo_data.get("tag_names", []):
            if tag_name in tag_map:
                db.add(TodoTag(todo_id=todo.id, tag_id=tag_map[tag_name].id))

        # 记录创建日志
        activity = ActivityLog(
            todo_id=todo.id,
            user_id=user.id,
            action=ActivityAction.CREATED,
            changes={
                "title": todo_data["title"],
                "priority": todo_data["priority"],
                "status": todo_data["status"],
            },
        )
        db.add(activity)

        status_emoji = {
            "pending": "⏳",
            "in_progress": "🔄",
            "completed": "✅",
        }
        print(
            f"  {status_emoji.get(todo_data['status'], '📝')} "
            f"创建 Todo: {todo_data['title']} "
            f"[{todo_data['priority']}] "
            f"标签: {', '.join(todo_data.get('tag_names', []))}"
        )


async def run_seed() -> None:
    """
    执行种子数据填充

    主函数：按顺序创建用户 → 标签 → Todo
    """
    print("\n🌱 开始填充种子数据...\n")
    print("=" * 50)

    async with async_session_factory() as db:
        # 步骤1：创建测试用户
        print("\n👤 创建测试用户:")
        users = await seed_users(db)

        # 步骤2：为第一个用户创建标签和 Todo
        main_user = users[0]  # admin@test.com
        print(f"\n🏷️  创建标签 (用户: {main_user.email}):")
        tag_map = await seed_tags(db, main_user)

        print(f"\n📝 创建示例 Todo (用户: {main_user.email}):")
        await seed_todos(db, main_user, tag_map)

        # 也为第二个用户创建标签（但不创建 Todo）
        if len(users) > 1:
            second_user = users[1]
            print(f"\n🏷️  创建标签 (用户: {second_user.email}):")
            await seed_tags(db, second_user)

        # 提交所有更改
        await db.commit()

    print("\n" + "=" * 50)
    print("✅ 种子数据填充完成！\n")
    print("测试账号:")
    for user_data in SEED_USERS:
        print(f"  📧 {user_data['email']} / {user_data['password']}")
    print()


# ============================
# 脚本入口
# ============================
if __name__ == "__main__":
    asyncio.run(run_seed())
