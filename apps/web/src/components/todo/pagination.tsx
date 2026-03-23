/**
 * 分页组件
 *
 * 学习要点：
 * 1. 分页 UI 最佳实践：显示首尾页 + 当前页附近 + 省略号
 * 2. 通过 Store 管理页码状态（切换页码自动触发请求）
 */
"use client";

import { useTodoStore } from "@/store/todo-store";
import { cn } from "@/lib/utils";
import { ChevronLeft, ChevronRight } from "lucide-react";

export function Pagination() {
    const { page, totalPages, setPage } = useTodoStore();

    // 页数不超过 1 页时不显示
    if (totalPages <= 1) return null;

    /**
     * 计算要显示的页码列表
     *
     * 策略：始终显示第一页和最后一页，当前页前后各显示 1 页，
     * 其余用省略号 (null) 表示
     */
    const getPageNumbers = (): (number | null)[] => {
        const pages: (number | null)[] = [];
        const delta = 1; // 当前页前后显示的页数

        for (let i = 1; i <= totalPages; i++) {
            if (
                i === 1 || // 第一页
                i === totalPages || // 最后一页
                (i >= page - delta && i <= page + delta) // 当前页附近
            ) {
                pages.push(i);
            } else if (pages[pages.length - 1] !== null) {
                pages.push(null); // 省略号
            }
        }

        return pages;
    };

    return (
        <div className="flex items-center justify-center gap-1">
            {/* 上一页 */}
            <button
                onClick={() => setPage(page - 1)}
                disabled={page <= 1}
                className={cn(
                    "flex items-center gap-1 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                    page <= 1 ? "text-gray-300 cursor-not-allowed" : "text-gray-600 hover:bg-gray-100",
                )}
            >
                <ChevronLeft className="h-4 w-4" />
                上一页
            </button>

            {/* 页码 */}
            {getPageNumbers().map((pageNum, idx) =>
                pageNum === null ? (
                    <span key={`ellipsis-${idx}`} className="px-2 text-gray-400">
                        ...
                    </span>
                ) : (
                    <button
                        key={pageNum}
                        onClick={() => setPage(pageNum)}
                        className={cn(
                            "h-8 w-8 rounded-lg text-sm font-medium transition-colors",
                            pageNum === page ? "bg-blue-600 text-white" : "text-gray-600 hover:bg-gray-100",
                        )}
                    >
                        {pageNum}
                    </button>
                ),
            )}

            {/* 下一页 */}
            <button
                onClick={() => setPage(page + 1)}
                disabled={page >= totalPages}
                className={cn(
                    "flex items-center gap-1 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                    page >= totalPages ? "text-gray-300 cursor-not-allowed" : "text-gray-600 hover:bg-gray-100",
                )}
            >
                下一页
                <ChevronRight className="h-4 w-4" />
            </button>
        </div>
    );
}
