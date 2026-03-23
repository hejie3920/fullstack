/**
 * Todo 筛选栏组件
 *
 * 提供状态筛选、优先级筛选、搜索和批量操作功能。
 */
"use client";

import { useState } from "react";
import { useTodoStore } from "@/store/todo-store";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { Search, Filter, CheckCheck, Archive, X } from "lucide-react";
import type { TodoStatus, TodoPriority } from "@enterprise-todo/shared";
import toast from "react-hot-toast";

/** 状态筛选选项 */
const statusOptions: { value: TodoStatus | "all"; label: string }[] = [
    { value: "all", label: "全部" },
    { value: "pending", label: "待处理" },
    { value: "in_progress", label: "进行中" },
    { value: "completed", label: "已完成" },
    { value: "archived", label: "已归档" },
];

/** 优先级筛选选项 */
const priorityOptions: { value: TodoPriority | "all"; label: string }[] = [
    { value: "all", label: "全部" },
    { value: "high", label: "🔴 高" },
    { value: "medium", label: "🟡 中" },
    { value: "low", label: "🟢 低" },
];

export function TodoFilters() {
    const { filters, setFilters, selectedIds, batchUpdateStatus, clearSelection, total } = useTodoStore();
    const [searchValue, setSearchValue] = useState(filters.search || "");

    /** 搜索防抖 */
    const handleSearch = (value: string) => {
        setSearchValue(value);
        // 使用简单的延迟搜索（生产环境建议使用 useDebouncedCallback）
        const timer = setTimeout(() => {
            setFilters({ search: value || undefined });
        }, 300);
        return () => clearTimeout(timer);
    };

    /** 批量完成 */
    const handleBatchComplete = async () => {
        const ids = Array.from(selectedIds);
        if (ids.length === 0) return;
        await batchUpdateStatus(ids, "completed");
        toast.success(`已批量完成 ${ids.length} 个 Todo`);
    };

    /** 批量归档 */
    const handleBatchArchive = async () => {
        const ids = Array.from(selectedIds);
        if (ids.length === 0) return;
        await batchUpdateStatus(ids, "archived");
        toast.success(`已批量归档 ${ids.length} 个 Todo`);
    };

    const hasSelection = selectedIds.size > 0;

    return (
        <div className="space-y-3">
            {/* 第一行：搜索 + 统计 */}
            <div className="flex items-center gap-4">
                {/* 搜索框 */}
                <div className="relative flex-1 max-w-sm">
                    <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
                    <input
                        type="text"
                        value={searchValue}
                        onChange={(e) => handleSearch(e.target.value)}
                        placeholder="搜索 Todo..."
                        className="w-full rounded-lg border border-gray-300 py-2 pl-10 pr-4 text-sm placeholder:text-gray-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
                    />
                    {searchValue && (
                        <button
                            onClick={() => handleSearch("")}
                            className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                        >
                            <X className="h-4 w-4" />
                        </button>
                    )}
                </div>

                {/* 总数统计 */}
                <span className="text-sm text-gray-500">
                    共 <strong className="text-gray-700">{total}</strong> 条
                </span>
            </div>

            {/* 第二行：筛选 + 批量操作 */}
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <Filter className="h-4 w-4 text-gray-400" />

                    {/* 状态筛选 */}
                    <div className="flex items-center gap-1">
                        {statusOptions.map((opt) => (
                            <button
                                key={opt.value}
                                onClick={() =>
                                    setFilters({
                                        status: opt.value === "all" ? undefined : (opt.value as TodoStatus),
                                    })
                                }
                                className={cn(
                                    "rounded-full px-3 py-1 text-xs font-medium transition-colors",
                                    (!filters.status && opt.value === "all") || filters.status === opt.value
                                        ? "bg-blue-100 text-blue-700"
                                        : "text-gray-500 hover:bg-gray-100",
                                )}
                            >
                                {opt.label}
                            </button>
                        ))}
                    </div>

                    {/* 分隔线 */}
                    <div className="h-4 w-px bg-gray-200" />

                    {/* 优先级筛选 */}
                    <div className="flex items-center gap-1">
                        {priorityOptions.map((opt) => (
                            <button
                                key={opt.value}
                                onClick={() =>
                                    setFilters({
                                        priority: opt.value === "all" ? undefined : (opt.value as TodoPriority),
                                    })
                                }
                                className={cn(
                                    "rounded-full px-3 py-1 text-xs font-medium transition-colors",
                                    (!filters.priority && opt.value === "all") || filters.priority === opt.value
                                        ? "bg-blue-100 text-blue-700"
                                        : "text-gray-500 hover:bg-gray-100",
                                )}
                            >
                                {opt.label}
                            </button>
                        ))}
                    </div>
                </div>

                {/* 批量操作按钮 */}
                {hasSelection && (
                    <div className="flex items-center gap-2">
                        <span className="text-xs text-gray-500">已选 {selectedIds.size} 项</span>
                        <Button
                            variant="outline"
                            size="sm"
                            leftIcon={<CheckCheck className="h-3.5 w-3.5" />}
                            onClick={handleBatchComplete}
                        >
                            批量完成
                        </Button>
                        <Button
                            variant="outline"
                            size="sm"
                            leftIcon={<Archive className="h-3.5 w-3.5" />}
                            onClick={handleBatchArchive}
                        >
                            批量归档
                        </Button>
                        <Button variant="ghost" size="sm" onClick={clearSelection}>
                            取消
                        </Button>
                    </div>
                )}
            </div>
        </div>
    );
}
