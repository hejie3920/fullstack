/**
 * API 请求/响应相关类型定义
 *
 * 定义前端发送请求和接收响应的类型结构。
 */

/** 登录请求体 */
export interface LoginRequest {
    email: string;
    password: string;
}

/** 注册请求体 */
export interface RegisterRequest {
    email: string;
    password: string;
    name: string;
}

/** 认证成功响应（包含 access token） */
export interface AuthResponse {
    accessToken: string;
    tokenType: string;
    user: import("./user.js").User;
}

/** 创建 Todo 请求体 */
export interface CreateTodoRequest {
    title: string;
    description?: string;
    priority?: import("./todo.js").TodoPriority;
    dueDate?: string;
    tagIds?: string[];
}

/** 更新 Todo 请求体 */
export interface UpdateTodoRequest {
    title?: string;
    description?: string | null;
    priority?: import("./todo.js").TodoPriority;
    dueDate?: string | null;
    tagIds?: string[];
}

/** 更新 Todo 状态请求体 */
export interface UpdateTodoStatusRequest {
    status: import("./todo.js").TodoStatus;
}

/** 批量更新 Todo 状态请求体 */
export interface BatchUpdateStatusRequest {
    ids: string[];
    status: import("./todo.js").TodoStatus;
}

/** 创建标签请求体 */
export interface CreateTagRequest {
    name: string;
    color?: string;
}

/** 更新标签请求体 */
export interface UpdateTagRequest {
    name?: string;
    color?: string;
}
