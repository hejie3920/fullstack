/**
 * 工具函数集合
 *
 * 学习要点：
 * - clsx：一个小巧的库，用于条件拼接 CSS 类名
 * - 比手动拼接字符串更优雅、更安全
 *
 * 使用示例：
 *   cn("base", isActive && "active", "extra") => "base active extra"
 *   cn("btn", { "btn-primary": true, "btn-disabled": false }) => "btn btn-primary"
 */
import { clsx, type ClassValue } from "clsx";

/**
 * 合并 CSS 类名
 *
 * 通过 clsx 实现条件类名拼接
 * 如果后续引入 tailwind-merge，可以在这里集成
 */
export function cn(...inputs: ClassValue[]) {
    return clsx(inputs);
}

/**
 * 格式化日期为中文友好格式
 */
export function formatDate(dateStr: string | null): string {
    if (!dateStr) return "无";
    const date = new Date(dateStr);
    return date.toLocaleDateString("zh-CN", {
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
    });
}

/**
 * 格式化相对时间（如：3分钟前、1小时前）
 */
export function formatRelativeTime(dateStr: string): string {
    const now = new Date();
    const date = new Date(dateStr);
    const diffMs = now.getTime() - date.getTime();
    const diffSec = Math.floor(diffMs / 1000);
    const diffMin = Math.floor(diffSec / 60);
    const diffHour = Math.floor(diffMin / 60);
    const diffDay = Math.floor(diffHour / 24);

    if (diffSec < 60) return "刚刚";
    if (diffMin < 60) return `${diffMin}分钟前`;
    if (diffHour < 24) return `${diffHour}小时前`;
    if (diffDay < 30) return `${diffDay}天前`;
    return formatDate(dateStr);
}

/**
 * 优先级标签映射
 */
export const priorityConfig = {
    low: { label: "低", color: "bg-gray-100 text-gray-700" },
    medium: { label: "中", color: "bg-yellow-100 text-yellow-700" },
    high: { label: "高", color: "bg-red-100 text-red-700" },
} as const;

/**
 * 状态标签映射
 */
export const statusConfig = {
    pending: { label: "待处理", color: "bg-gray-100 text-gray-700" },
    in_progress: { label: "进行中", color: "bg-blue-100 text-blue-700" },
    completed: { label: "已完成", color: "bg-green-100 text-green-700" },
    archived: { label: "已归档", color: "bg-purple-100 text-purple-700" },
} as const;
