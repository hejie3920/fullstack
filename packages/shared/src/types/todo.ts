/**
 * Todo 相关类型定义
 *
 * 这些类型与后端 Pydantic 模型保持一致。
 * 枚举值也要和后端 Python Enum 对应。
 */

/** Todo 状态枚举 */
export type TodoStatus = "pending" | "in_progress" | "completed" | "archived";

/** Todo 优先级枚举 */
export type TodoPriority = "low" | "medium" | "high";

/** 标签类型 */
export interface Tag {
    id: string;
    name: string;
    color: string;
    todoCount?: number;
}

/** Todo 完整类型（列表和详情接口返回） */
export interface Todo {
    id: string;
    title: string;
    description: string | null;
    status: TodoStatus;
    priority: TodoPriority;
    dueDate: string | null;
    tags: Tag[];
    createdAt: string;
    updatedAt: string;
}

/** 分页响应通用类型 */
export interface PaginatedResponse<T> {
    items: T[];
    total: number;
    page: number;
    limit: number;
    totalPages: number;
}

/** 操作日志类型 */
export interface ActivityLog {
    id: string;
    todoId: string;
    userId: string;
    action: "created" | "updated" | "status_changed" | "deleted";
    changes: Record<string, unknown>;
    createdAt: string;
}

/** API 通用错误响应 */
export interface ApiError {
    detail: string;
    statusCode: number;
}
