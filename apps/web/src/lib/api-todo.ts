/**
 * Todo API 服务
 *
 * 封装所有 Todo 相关的 HTTP 请求。
 * 提供 CRUD + 批量操作 + 状态变更接口。
 */
import type {
    Todo,
    PaginatedResponse,
    CreateTodoRequest,
    UpdateTodoRequest,
    UpdateTodoStatusRequest,
    BatchUpdateStatusRequest,
    Tag,
    CreateTagRequest,
} from "@enterprise-todo/shared";
import apiClient from "./api-client";

// ============================
// Todo CRUD
// ============================

/** Todo 列表查询参数 */
export interface TodoListParams {
    page?: number;
    limit?: number;
    status?: string;
    priority?: string;
    search?: string;
    tag_id?: string;
    sort_by?: string;
    sort_order?: "asc" | "desc";
}

/**
 * 获取 Todo 列表（分页 + 筛选）
 */
export async function getTodos(params: TodoListParams = {}): Promise<PaginatedResponse<Todo>> {
    const res = await apiClient.get("/todos", { params });
    return res.data;
}

/**
 * 获取单个 Todo 详情
 */
export async function getTodoById(id: string): Promise<Todo> {
    const res = await apiClient.get(`/todos/${id}`);
    return res.data;
}

/**
 * 创建 Todo
 */
export async function createTodo(data: CreateTodoRequest): Promise<Todo> {
    const res = await apiClient.post("/todos", data);
    return res.data;
}

/**
 * 更新 Todo
 */
export async function updateTodo(id: string, data: UpdateTodoRequest): Promise<Todo> {
    const res = await apiClient.patch(`/todos/${id}`, data);
    return res.data;
}

/**
 * 更新 Todo 状态
 */
export async function updateTodoStatus(id: string, data: UpdateTodoStatusRequest): Promise<Todo> {
    const res = await apiClient.patch(`/todos/${id}/status`, data);
    return res.data;
}

/**
 * 删除 Todo（软删除）
 */
export async function deleteTodo(id: string): Promise<void> {
    await apiClient.delete(`/todos/${id}`);
}

/**
 * 批量更新 Todo 状态
 */
export async function batchUpdateStatus(data: BatchUpdateStatusRequest): Promise<{ updated: number }> {
    const res = await apiClient.patch("/todos/batch/status", data);
    return res.data;
}

// ============================
// 标签 CRUD
// ============================

/**
 * 获取所有标签
 */
export async function getTags(): Promise<Tag[]> {
    const res = await apiClient.get("/tags");
    return res.data;
}

/**
 * 创建标签
 */
export async function createTag(data: CreateTagRequest): Promise<Tag> {
    const res = await apiClient.post("/tags", data);
    return res.data;
}

/**
 * 删除标签
 */
export async function deleteTag(id: string): Promise<void> {
    await apiClient.delete(`/tags/${id}`);
}
