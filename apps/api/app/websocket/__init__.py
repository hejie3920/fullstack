"""
WebSocket 连接管理器

管理所有活跃的 WebSocket 连接，支持按用户分组广播。

学习要点：
1. WebSocket 是全双工通信协议，服务端可以主动推送消息给客户端
2. 与 HTTP 的区别：HTTP 是请求-响应模式，WebSocket 是持久连接
3. ConnectionManager 维护所有活跃连接，实现精准推送
4. 使用 dict 按 user_id 分组，支持同一用户多设备同步

连接管理示意：
┌─────────────────────────────────────────┐
│          ConnectionManager               │
│                                         │
│  connections = {                         │
│    "user_1": [ws1, ws2],  ← 两个设备    │
│    "user_2": [ws3],       ← 一个设备    │
│  }                                      │
│                                         │
│  broadcast("user_1", data)              │
│    → ws1.send(data)                     │
│    → ws2.send(data)                     │
└─────────────────────────────────────────┘
"""

import json
from collections import defaultdict

from fastapi import WebSocket

from app.core.logging import get_logger

logger = get_logger(__name__)


class ConnectionManager:
    """
    WebSocket 连接管理器

    功能：
    - 管理用户 → WebSocket 连接的映射关系
    - 支持同一用户多个连接（多设备/多标签页）
    - 按用户 ID 定向广播消息
    - 向所有连接广播消息
    """

    def __init__(self) -> None:
        # 用户 ID → WebSocket 连接列表
        # defaultdict 自动为新 key 创建空列表
        self._connections: dict[str, list[WebSocket]] = defaultdict(list)

    async def connect(self, websocket: WebSocket, user_id: str) -> None:
        """
        接受新的 WebSocket 连接

        参数：
            websocket: WebSocket 连接对象
            user_id: 用户 ID（字符串）
        """
        await websocket.accept()
        self._connections[user_id].append(websocket)
        logger.info("WebSocket 连接建立", user_id=user_id, total=self.total_connections)

    def disconnect(self, websocket: WebSocket, user_id: str) -> None:
        """
        移除断开的 WebSocket 连接
        """
        if user_id in self._connections:
            self._connections[user_id] = [
                ws for ws in self._connections[user_id] if ws != websocket
            ]
            # 如果该用户没有连接了，删除 key
            if not self._connections[user_id]:
                del self._connections[user_id]
        logger.info("WebSocket 连接断开", user_id=user_id, total=self.total_connections)

    async def send_to_user(self, user_id: str, data: dict) -> None:
        """
        向指定用户的所有连接发送消息

        参数：
            user_id: 目标用户 ID
            data: 要发送的数据（会被序列化为 JSON）
        """
        message = json.dumps(data, default=str, ensure_ascii=False)
        dead_connections = []

        for ws in self._connections.get(user_id, []):
            try:
                await ws.send_text(message)
            except Exception:
                dead_connections.append(ws)

        # 清理已断开的连接
        for ws in dead_connections:
            self.disconnect(ws, user_id)

    async def broadcast(self, data: dict, exclude_user: str | None = None) -> None:
        """
        向所有连接广播消息

        参数：
            data: 要广播的数据
            exclude_user: 排除的用户 ID（不向该用户发送）
        """
        message = json.dumps(data, default=str, ensure_ascii=False)

        for user_id, connections in list(self._connections.items()):
            if exclude_user and user_id == exclude_user:
                continue
            dead = []
            for ws in connections:
                try:
                    await ws.send_text(message)
                except Exception:
                    dead.append(ws)
            for ws in dead:
                self.disconnect(ws, user_id)

    @property
    def total_connections(self) -> int:
        """当前总连接数"""
        return sum(len(conns) for conns in self._connections.values())

    @property
    def online_users(self) -> int:
        """当前在线用户数"""
        return len(self._connections)


# 全局连接管理器实例（单例模式）
manager = ConnectionManager()
