/**
 * 仪表盘主页面
 *
 * 这是登录后的主界面，集成了：
 * - 顶部导航栏（用户信息 + 退出）
 * - 创建 Todo 入口
 * - 筛选栏
 * - Todo 列表
 * - 分页
 * - WebSocket 实时更新
 *
 * 学习要点：
 * 1. useEffect 初始化数据（fetchTodos + fetchTags）
 * 2. WebSocket 实时推送更新列表
 * 3. Modal 弹窗管理（创建/编辑）
 */
"use client";

import { useEffect, useState, useCallback } from "react";
import { useAuthStore } from "@/store/auth-store";
import { useTodoStore } from "@/store/todo-store";
import { useWebSocket } from "@/hooks/use-websocket";
import { TodoCard } from "@/components/todo/todo-card";
import { TodoForm } from "@/components/todo/todo-form";
import { TodoFilters } from "@/components/todo/todo-filters";
import { Pagination } from "@/components/todo/pagination";
import { Modal } from "@/components/ui/modal";
import { Button } from "@/components/ui/button";
import type { Todo } from "@enterprise-todo/shared";
import { Plus, LogOut, ListTodo, Wifi, WifiOff, Loader2 } from "lucide-react";
import toast, { Toaster } from "react-hot-toast";

export default function DashboardPage() {
    const { user, logout } = useAuthStore();
    const { todos, isLoading, fetchTodos, fetchTags, error } = useTodoStore();

    // 弹窗状态
    const [showCreateModal, setShowCreateModal] = useState(false);
    const [editingTodo, setEditingTodo] = useState<Todo | null>(null);

    // ============================
    // 初始化数据
    // ============================
    useEffect(() => {
        fetchTodos();
        fetchTags();
    }, [fetchTodos, fetchTags]);

    // ============================
    // WebSocket 实时更新
    // ============================

    /** 收到实时推送后刷新列表 */
    const handleWsUpdate = useCallback(() => {
        fetchTodos();
    }, [fetchTodos]);

    const { isConnected } = useWebSocket({
        onTodoCreated: handleWsUpdate,
        onTodoUpdated: handleWsUpdate,
        onTodoDeleted: handleWsUpdate,
    });

    // ============================
    // 错误提示
    // ============================
    useEffect(() => {
        if (error) {
            toast.error(error);
        }
    }, [error]);

    // ============================
    // 退出登录
    // ============================
    const handleLogout = async () => {
        await logout();
        // AuthGuard 会自动跳转到登录页
    };

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Toast 通知 */}
            <Toaster
                position="top-right"
                toastOptions={{
                    duration: 3000,
                    style: {
                        borderRadius: "10px",
                        background: "#333",
                        color: "#fff",
                    },
                }}
            />

            {/* ============================
          顶部导航栏
          ============================ */}
            <header className="sticky top-0 z-40 border-b border-gray-200 bg-white/80 backdrop-blur-md">
                <div className="mx-auto flex h-16 max-w-5xl items-center justify-between px-6">
                    {/* 左侧：Logo + 标题 */}
                    <div className="flex items-center gap-3">
                        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-600">
                            <ListTodo className="h-5 w-5 text-white" />
                        </div>
                        <h1 className="text-lg font-semibold text-gray-900">TodoList</h1>

                        {/* WebSocket 连接状态 */}
                        <div className="flex items-center gap-1 ml-3">
                            {isConnected ? (
                                <Wifi className="h-3.5 w-3.5 text-green-500" />
                            ) : (
                                <WifiOff className="h-3.5 w-3.5 text-gray-400" />
                            )}
                            <span className="text-xs text-gray-400">{isConnected ? "实时同步" : "离线"}</span>
                        </div>
                    </div>

                    {/* 右侧：用户信息 + 退出 */}
                    <div className="flex items-center gap-4">
                        <span className="text-sm text-gray-600">
                            你好，<strong>{user?.name || user?.email}</strong>
                        </span>
                        <Button
                            variant="ghost"
                            size="sm"
                            leftIcon={<LogOut className="h-4 w-4" />}
                            onClick={handleLogout}
                        >
                            退出
                        </Button>
                    </div>
                </div>
            </header>

            {/* ============================
          主内容区
          ============================ */}
            <main className="mx-auto max-w-5xl px-6 py-8">
                {/* 标题行 + 新建按钮 */}
                <div className="mb-6 flex items-center justify-between">
                    <div>
                        <h2 className="text-2xl font-bold text-gray-900">我的任务</h2>
                        <p className="mt-1 text-sm text-gray-500">管理你的待办事项，保持高效</p>
                    </div>
                    <Button leftIcon={<Plus className="h-4 w-4" />} onClick={() => setShowCreateModal(true)}>
                        新建 Todo
                    </Button>
                </div>

                {/* 筛选栏 */}
                <div className="mb-6">
                    <TodoFilters />
                </div>

                {/* Todo 列表 */}
                <div className="space-y-3">
                    {isLoading && todos.length === 0 ? (
                        // 首次加载
                        <div className="flex items-center justify-center py-20">
                            <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
                        </div>
                    ) : todos.length === 0 ? (
                        // 空状态
                        <div className="flex flex-col items-center justify-center py-20 text-gray-400">
                            <ListTodo className="h-16 w-16 mb-4 opacity-30" />
                            <p className="text-lg font-medium">还没有任务</p>
                            <p className="mt-1 text-sm">点击「新建 Todo」创建你的第一个任务</p>
                        </div>
                    ) : (
                        // 列表渲染
                        todos.map((todo) => <TodoCard key={todo.id} todo={todo} onEdit={(t) => setEditingTodo(t)} />)
                    )}
                </div>

                {/* 分页 */}
                <div className="mt-8">
                    <Pagination />
                </div>
            </main>

            {/* ============================
          创建 Todo 弹窗
          ============================ */}
            <Modal isOpen={showCreateModal} onClose={() => setShowCreateModal(false)} title="新建 Todo">
                <TodoForm onSuccess={() => setShowCreateModal(false)} />
            </Modal>

            {/* ============================
          编辑 Todo 弹窗
          ============================ */}
            <Modal isOpen={!!editingTodo} onClose={() => setEditingTodo(null)} title="编辑 Todo">
                {editingTodo && <TodoForm initialData={editingTodo} onSuccess={() => setEditingTodo(null)} />}
            </Modal>
        </div>
    );
}
