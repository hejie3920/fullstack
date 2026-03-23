/**
 * WebSocket Hook - 实时 Todo 更新
 *
 * 学习要点：
 * 1. WebSocket 是全双工通信协议，服务端可以主动推送消息
 * 2. 指数退避重连：断线后等待 1s、2s、4s、8s... 再重连（防止服务器雪崩）
 * 3. 心跳机制：定期发送 ping 保持连接活跃
 * 4. useRef 保存 WebSocket 实例，避免重渲染丢失引用
 *
 * 使用方式：
 *   const { isConnected } = useWebSocket({
 *     onTodoCreated: (todo) => console.log('新 Todo:', todo),
 *   });
 */
"use client";

import { useEffect, useRef, useCallback, useState } from "react";
import { getAccessToken } from "@/lib/api-client";

/** WebSocket 消息类型 */
interface WsMessage {
    type: "todo_created" | "todo_updated" | "todo_deleted" | "ping" | "pong";
    data?: unknown;
}

/** Hook 参数 */
interface UseWebSocketOptions {
    /** 收到新 Todo 创建事件 */
    onTodoCreated?: (data: unknown) => void;
    /** 收到 Todo 更新事件 */
    onTodoUpdated?: (data: unknown) => void;
    /** 收到 Todo 删除事件 */
    onTodoDeleted?: (data: unknown) => void;
    /** 是否启用（默认 true） */
    enabled?: boolean;
}

/** Hook 返回值 */
interface UseWebSocketReturn {
    /** 是否已连接 */
    isConnected: boolean;
    /** 重连次数 */
    reconnectCount: number;
}

/**
 * 指数退避重连 WebSocket Hook
 */
export function useWebSocket(options: UseWebSocketOptions = {}): UseWebSocketReturn {
    const { onTodoCreated, onTodoUpdated, onTodoDeleted, enabled = true } = options;

    const [isConnected, setIsConnected] = useState(false);
    const [reconnectCount, setReconnectCount] = useState(0);

    // 使用 ref 保持实例引用（不触发重渲染）
    const wsRef = useRef<WebSocket | null>(null);
    const reconnectTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
    const heartbeatTimerRef = useRef<ReturnType<typeof setInterval> | null>(null);
    const reconnectCountRef = useRef(0);

    /** 最大重连次数 */
    const MAX_RECONNECT = 10;
    /** 基础重连间隔（毫秒） */
    const BASE_DELAY = 1000;
    /** 最大重连间隔 */
    const MAX_DELAY = 30000;
    /** 心跳间隔（30 秒） */
    const HEARTBEAT_INTERVAL = 30000;

    // 使用 ref 存储回调，避免 useEffect 依赖变化导致重连
    const callbacksRef = useRef({ onTodoCreated, onTodoUpdated, onTodoDeleted });
    callbacksRef.current = { onTodoCreated, onTodoUpdated, onTodoDeleted };

    /**
     * 计算指数退避延迟时间
     *
     * 指数退避公式：delay = min(baseDelay * 2^attempt, maxDelay)
     * 加入随机抖动 (jitter) 防止所有客户端同时重连
     */
    const getReconnectDelay = useCallback((attempt: number): number => {
        const exponentialDelay = BASE_DELAY * Math.pow(2, attempt);
        const capped = Math.min(exponentialDelay, MAX_DELAY);
        // 添加 ±25% 的随机抖动
        const jitter = capped * 0.25 * (Math.random() * 2 - 1);
        return Math.round(capped + jitter);
    }, []);

    /**
     * 启动心跳
     */
    const startHeartbeat = useCallback(() => {
        // 清除旧的心跳定时器
        if (heartbeatTimerRef.current) {
            clearInterval(heartbeatTimerRef.current);
        }

        heartbeatTimerRef.current = setInterval(() => {
            if (wsRef.current?.readyState === WebSocket.OPEN) {
                wsRef.current.send(JSON.stringify({ type: "ping" }));
            }
        }, HEARTBEAT_INTERVAL);
    }, []);

    /**
     * 处理收到的消息
     */
    const handleMessage = useCallback((event: MessageEvent) => {
        try {
            const message: WsMessage = JSON.parse(event.data);
            const { onTodoCreated, onTodoUpdated, onTodoDeleted } = callbacksRef.current;

            switch (message.type) {
                case "todo_created":
                    onTodoCreated?.(message.data);
                    break;
                case "todo_updated":
                    onTodoUpdated?.(message.data);
                    break;
                case "todo_deleted":
                    onTodoDeleted?.(message.data);
                    break;
                case "pong":
                    // 心跳响应，连接正常
                    break;
                default:
                    console.warn("[WebSocket] 未知消息类型:", message.type);
            }
        } catch {
            console.error("[WebSocket] 消息解析失败:", event.data);
        }
    }, []);

    /**
     * 建立 WebSocket 连接
     */
    const connect = useCallback(() => {
        // 获取 Token 用于认证
        const token = getAccessToken();
        if (!token) {
            console.warn("[WebSocket] 未登录，跳过连接");
            return;
        }

        // 关闭旧连接
        if (wsRef.current) {
            wsRef.current.close();
        }

        // 构建 WebSocket URL
        const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
        const host = process.env.NEXT_PUBLIC_WS_URL || `${protocol}//${window.location.host}`;
        const wsUrl = `${host}/api/v1/ws/todos?token=${token}`;

        console.info("[WebSocket] 正在连接:", wsUrl.replace(token, "***"));

        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        // ---- 连接成功 ----
        ws.onopen = () => {
            console.info("[WebSocket] 连接成功");
            setIsConnected(true);
            reconnectCountRef.current = 0;
            setReconnectCount(0);
            startHeartbeat();
        };

        // ---- 收到消息 ----
        ws.onmessage = handleMessage;

        // ---- 连接关闭 ----
        ws.onclose = (event) => {
            console.info(`[WebSocket] 连接关闭: code=${event.code}, reason=${event.reason}`);
            setIsConnected(false);

            // 清除心跳
            if (heartbeatTimerRef.current) {
                clearInterval(heartbeatTimerRef.current);
            }

            // 非主动关闭 && 未超过最大重连次数 -> 重连
            if (event.code !== 1000 && reconnectCountRef.current < MAX_RECONNECT) {
                const delay = getReconnectDelay(reconnectCountRef.current);
                console.info(`[WebSocket] 将在 ${delay}ms 后重连 (第 ${reconnectCountRef.current + 1} 次)`);

                reconnectTimerRef.current = setTimeout(() => {
                    reconnectCountRef.current += 1;
                    setReconnectCount(reconnectCountRef.current);
                    connect();
                }, delay);
            } else if (reconnectCountRef.current >= MAX_RECONNECT) {
                console.error("[WebSocket] 达到最大重连次数，停止重连");
            }
        };

        // ---- 连接错误 ----
        ws.onerror = (event) => {
            console.error("[WebSocket] 连接错误:", event);
        };
    }, [startHeartbeat, handleMessage, getReconnectDelay]);

    /**
     * 主 Effect：管理 WebSocket 生命周期
     */
    useEffect(() => {
        if (!enabled) return;

        connect();

        // 清理函数：组件卸载时关闭连接
        return () => {
            // 清除重连定时器
            if (reconnectTimerRef.current) {
                clearTimeout(reconnectTimerRef.current);
            }
            // 清除心跳定时器
            if (heartbeatTimerRef.current) {
                clearInterval(heartbeatTimerRef.current);
            }
            // 正常关闭连接（code=1000 不触发重连）
            if (wsRef.current) {
                wsRef.current.close(1000, "组件卸载");
            }
        };
    }, [enabled, connect]);

    return { isConnected, reconnectCount };
}
