/**
 * Todo 卡片组件
 *
 * 单个 Todo 的展示卡片，包含：
 * - 勾选框（切换完成状态）
 * - 标题和描述
 * - 优先级和状态标签
 * - 标签列表
 * - 操作按钮（编辑、删除）
 */
"use client";

import type { Todo, TodoStatus } from "@enterprise-todo/shared";
import { cn, priorityConfig, statusConfig, formatDate, formatRelativeTime } from "@/lib/utils";
import { useTodoStore } from "@/store/todo-store";
import { CheckCircle2, Circle, Clock, Trash2, Calendar, Tag } from "lucide-react";
import toast from "react-hot-toast";

interface TodoCardProps {
    todo: Todo;
    /** 点击编辑回调 */
    onEdit?: (todo: Todo) => void;
}

export function TodoCard({ todo, onEdit }: TodoCardProps) {
    const { toggleTodoStatus, removeTodo, toggleSelect, selectedIds } = useTodoStore();

    const isSelected = selectedIds.has(todo.id);
    const isCompleted = todo.status === "completed";

    /**
     * 点击勾选：切换完成/待处理状态
     */
    const handleToggle = async () => {
        const newStatus: TodoStatus = isCompleted ? "pending" : "completed";
        await toggleTodoStatus(todo.id, newStatus);
        toast.success(isCompleted ? "已标记为待处理" : "已完成！🎉");
    };

    /**
     * 删除 Todo
     */
    const handleDelete = async () => {
        if (!confirm("确定要删除这个 Todo 吗？")) return;
        await removeTodo(todo.id);
        toast.success("已删除");
    };

    return (
        <div
            className={cn(
                "group rounded-lg border bg-white p-4 transition-all duration-200",
                "hover:shadow-md hover:border-gray-300",
                isSelected && "ring-2 ring-blue-500/20 border-blue-300",
                isCompleted && "opacity-75",
            )}
        >
            <div className="flex items-start gap-3">
                {/* 多选勾选框 */}
                <input
                    type="checkbox"
                    checked={isSelected}
                    onChange={() => toggleSelect(todo.id)}
                    className="mt-1 h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                    aria-label="选中此 Todo"
                />

                {/* 完成状态图标 */}
                <button
                    onClick={handleToggle}
                    className="mt-0.5 shrink-0 transition-colors"
                    aria-label={isCompleted ? "标记为未完成" : "标记为完成"}
                >
                    {isCompleted ? (
                        <CheckCircle2 className="h-5 w-5 text-green-500" />
                    ) : (
                        <Circle className="h-5 w-5 text-gray-300 hover:text-green-400" />
                    )}
                </button>

                {/* 内容区域 */}
                <div className="min-w-0 flex-1">
                    {/* 标题行 */}
                    <div className="flex items-center gap-2">
                        <h3
                            className={cn(
                                "text-sm font-medium text-gray-900 cursor-pointer hover:text-blue-600",
                                isCompleted && "line-through text-gray-500",
                            )}
                            onClick={() => onEdit?.(todo)}
                        >
                            {todo.title}
                        </h3>

                        {/* 优先级标签 */}
                        <span
                            className={cn(
                                "inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium",
                                priorityConfig[todo.priority].color,
                            )}
                        >
                            {priorityConfig[todo.priority].label}
                        </span>

                        {/* 状态标签 */}
                        <span
                            className={cn(
                                "inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium",
                                statusConfig[todo.status].color,
                            )}
                        >
                            {statusConfig[todo.status].label}
                        </span>
                    </div>

                    {/* 描述 */}
                    {todo.description && <p className="mt-1 text-sm text-gray-500 line-clamp-2">{todo.description}</p>}

                    {/* 元信息行 */}
                    <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-gray-400">
                        {/* 截止日期 */}
                        {todo.dueDate && (
                            <span className="flex items-center gap-1">
                                <Calendar className="h-3.5 w-3.5" />
                                {formatDate(todo.dueDate)}
                            </span>
                        )}

                        {/* 创建时间 */}
                        <span className="flex items-center gap-1">
                            <Clock className="h-3.5 w-3.5" />
                            {formatRelativeTime(todo.createdAt)}
                        </span>

                        {/* 标签 */}
                        {todo.tags?.length > 0 && (
                            <div className="flex items-center gap-1">
                                <Tag className="h-3.5 w-3.5" />
                                {todo.tags.map((tag) => (
                                    <span
                                        key={tag.id}
                                        className="inline-flex items-center rounded-full px-2 py-0.5 text-xs"
                                        style={{
                                            backgroundColor: `${tag.color}20`,
                                            color: tag.color,
                                        }}
                                    >
                                        {tag.name}
                                    </span>
                                ))}
                            </div>
                        )}
                    </div>
                </div>

                {/* 操作按钮（hover 时显示） */}
                <div className="flex shrink-0 items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                    <button
                        onClick={handleDelete}
                        className="rounded-lg p-1.5 text-gray-400 hover:bg-red-50 hover:text-red-500 transition-colors"
                        aria-label="删除"
                    >
                        <Trash2 className="h-4 w-4" />
                    </button>
                </div>
            </div>
        </div>
    );
}
