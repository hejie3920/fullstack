"""
WebSocket 端点 - Todo 实时同步

提供 WebSocket 连接端点，用于 Todo 数据的实时推送。

学习要点：
1. WebSocket 路由使用 @app.websocket() 装饰器
2. JWT 认证通过 URL 查询参数传递（WebSocket 不支持自定义请求头）
3. 连接建立后保持长连接，服务端主动推送数据变更
4. 客户端断开时需要清理连接资源

使用方式（前端）：
  const ws = new WebSocket("ws://localhost:8000/ws/todos?token=<jwt_token>")
  ws.onmessage = (event) => {
    const data = JSON.parse(event.data)
    // data.type: "todo_created" | "todo_updated" | "todo_deleted" | "todo_status_changed"
    // data.payload: Todo 数据
  }

消息格式：
{
  "type": "todo_created",
  "payload": { "id": "...", "title": "...", ... }
}
"""

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.core.logging import get_logger
from app.core.security import verify_access_token
from app.websocket import manager

logger = get_logger(__name__)

router = APIRouter()


@router.websocket("/ws/todos")
async def websocket_todos(
    websocket: WebSocket,
    token: str = Query(..., description="JWT Access Token"),
):
    """
    Todo 实时同步 WebSocket 端点

    连接流程：
    1. 客户端通过 ?token=xxx 传递 JWT
    2. 服务端验证 JWT，提取用户 ID
    3. 验证通过 → 接受连接，加入连接池
    4. 验证失败 → 关闭连接（code=4001）
    5. 保持连接，等待服务端推送或客户端断开

    消息类型：
    - todo_created: 新建 Todo
    - todo_updated: 更新 Todo
    - todo_deleted: 删除 Todo
    - todo_status_changed: Todo 状态变更
    - todo_batch_updated: 批量更新
    """
    # 步骤1：验证 JWT Token
    payload = verify_access_token(token)
    if payload is None:
        await websocket.close(code=4001, reason="无效的认证令牌")
        return

    user_id = payload.get("sub")
    if not user_id:
        await websocket.close(code=4001, reason="无效的认证令牌")
        return

    # 步骤2：接受连接，加入连接池
    await manager.connect(websocket, user_id)

    try:
        # 步骤3：保持连接，监听客户端消息
        # WebSocket 需要持续读取消息以检测断开
        while True:
            # 接收客户端消息（主要用于心跳/保活）
            data = await websocket.receive_text()

            # 客户端发送 "ping" 时回复 "pong"
            if data == "ping":
                await websocket.send_text("pong")

    except WebSocketDisconnect:
        # 客户端主动断开连接
        manager.disconnect(websocket, user_id)
    except Exception as e:
        # 异常断开
        logger.error("WebSocket 异常断开", user_id=user_id, error=str(e))
        manager.disconnect(websocket, user_id)


# ============================
# 广播辅助函数（供 Todo 服务层调用）
# ============================

async def broadcast_todo_event(user_id: str, event_type: str, payload: dict) -> None:
    """
    广播 Todo 事件给指定用户

    参数：
        user_id: 用户 ID
        event_type: 事件类型（todo_created, todo_updated 等）
        payload: 事件数据
    """
    await manager.send_to_user(user_id, {
        "type": event_type,
        "payload": payload,
    })
