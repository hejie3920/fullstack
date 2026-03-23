/**
 * Todo 状态管理 (Zustand Store)
 *
 * 管理 Todo 列表数据、筛选条件、分页状态。
 *
 * 学习要点：
 * 1. 将异步操作（API 调用）放在 Store 的 action 中
 * 2. 乐观更新（Optimistic Update）：先更新 UI，再发送请求
 * 3. 分页数据管理：维护 page、total 等元信息
 */
import { create } from "zustand";
import type { Todo, Tag, TodoStatus, TodoPriority } from "@enterprise-todo/shared";
import * as todoApi from "@/lib/api-todo";
import type { TodoListParams } from "@/lib/api-todo";

/** 筛选条件 */
interface Filters {
    status?: TodoStatus;
    priority?: TodoPriority;
    search?: string;
    tagId?: string;
}

/** Store 状态类型 */
interface TodoState {
    /** Todo 列表 */
    todos: Todo[];
    /** 总数 */
    total: number;
    /** 当前页码 */
    page: number;
    /** 每页条数 */
    limit: number;
    /** 总页数 */
    totalPages: number;
    /** 加载状态 */
    isLoading: boolean;
    /** 错误信息 */
    error: string | null;
    /** 筛选条件 */
    filters: Filters;
    /** 标签列表 */
    tags: Tag[];
    /** 选中的 Todo ID 集合（用于批量操作） */
    selectedIds: Set<string>;
}

/** Store 操作类型 */
interface TodoActions {
    /** 获取 Todo 列表 */
    fetchTodos: (params?: TodoListParams) => Promise<void>;
    /** 创建 Todo */
    addTodo: (data: todoApi.TodoListParams & { title: string }) => Promise<void>;
    /** 更新 Todo */
    updateTodo: (id: string, data: Partial<Todo>) => Promise<void>;
    /** 切换 Todo 状态（完成/未完成） */
    toggleTodoStatus: (id: string, status: TodoStatus) => Promise<void>;
    /** 删除 Todo */
    removeTodo: (id: string) => Promise<void>;
    /** 批量更新状态 */
    batchUpdateStatus: (ids: string[], status: TodoStatus) => Promise<void>;
    /** 设置筛选条件 */
    setFilters: (filters: Partial<Filters>) => void;
    /** 设置页码 */
    setPage: (page: number) => void;
    /** 获取标签列表 */
    fetchTags: () => Promise<void>;
    /** 切换选中 */
    toggleSelect: (id: string) => void;
    /** 全选/取消全选 */
    toggleSelectAll: () => void;
    /** 清除选中 */
    clearSelection: () => void;
}

/**
 * Todo Store
 */
export const useTodoStore = create<TodoState & TodoActions>((set, get) => ({
    // ---- 初始状态 ----
    todos: [],
    total: 0,
    page: 1,
    limit: 20,
    totalPages: 0,
    isLoading: false,
    error: null,
    filters: {},
    tags: [],
    selectedIds: new Set<string>(),

    // ---- 获取列表 ----
    fetchTodos: async (params?: TodoListParams) => {
        set({ isLoading: true, error: null });
        try {
            const { page, limit, filters } = get();
            const queryParams: TodoListParams = {
                page,
                limit,
                // 展开筛选条件
                ...(filters.status && { status: filters.status }),
                ...(filters.priority && { priority: filters.priority }),
                ...(filters.search && { search: filters.search }),
                ...(filters.tagId && { tag_id: filters.tagId }),
                // 覆盖参数
                ...params,
            };

            const data = await todoApi.getTodos(queryParams);
            set({
                todos: data.items,
                total: data.total,
                totalPages: data.totalPages,
                isLoading: false,
            });
        } catch {
            set({ error: "获取 Todo 列表失败", isLoading: false });
        }
    },

    // ---- 创建 Todo ----
    addTodo: async (data) => {
        set({ isLoading: true });
        try {
            await todoApi.createTodo(data);
            // 创建后刷新列表
            await get().fetchTodos();
        } catch {
            set({ error: "创建 Todo 失败", isLoading: false });
        }
    },

    // ---- 更新 Todo ----
    updateTodo: async (id, data) => {
        try {
            const updated = await todoApi.updateTodo(id, data);
            // 在列表中直接替换更新后的数据（避免重新请求整个列表）
            set((state) => ({
                todos: state.todos.map((t) => (t.id === id ? updated : t)),
            }));
        } catch {
            set({ error: "更新 Todo 失败" });
        }
    },

    // ---- 切换状态 ----
    toggleTodoStatus: async (id, status) => {
        // 乐观更新：先在 UI 中更新状态
        set((state) => ({
            todos: state.todos.map((t) => (t.id === id ? { ...t, status } : t)),
        }));

        try {
            await todoApi.updateTodoStatus(id, { status });
        } catch {
            // 回滚：如果请求失败，重新获取列表
            await get().fetchTodos();
            set({ error: "更新状态失败" });
        }
    },

    // ---- 删除 Todo ----
    removeTodo: async (id) => {
        // 乐观删除
        const prevTodos = get().todos;
        set((state) => ({
            todos: state.todos.filter((t) => t.id !== id),
            total: state.total - 1,
        }));

        try {
            await todoApi.deleteTodo(id);
        } catch {
            // 回滚
            set({ todos: prevTodos, error: "删除失败" });
        }
    },

    // ---- 批量更新状态 ----
    batchUpdateStatus: async (ids, status) => {
        try {
            await todoApi.batchUpdateStatus({ ids, status });
            await get().fetchTodos();
            set({ selectedIds: new Set() }); // 清除选中
        } catch {
            set({ error: "批量更新失败" });
        }
    },

    // ---- 设置筛选条件 ----
    setFilters: (filters) => {
        set((state) => ({
            filters: { ...state.filters, ...filters },
            page: 1, // 切换筛选条件时回到第一页
        }));
        // 自动重新请求
        get().fetchTodos();
    },

    // ---- 设置页码 ----
    setPage: (page) => {
        set({ page });
        get().fetchTodos();
    },

    // ---- 获取标签列表 ----
    fetchTags: async () => {
        try {
            const tags = await todoApi.getTags();
            set({ tags });
        } catch {
            // 标签加载失败不阻塞主流程
        }
    },

    // ---- 切换选中 ----
    toggleSelect: (id) => {
        set((state) => {
            const newSet = new Set(state.selectedIds);
            if (newSet.has(id)) {
                newSet.delete(id);
            } else {
                newSet.add(id);
            }
            return { selectedIds: newSet };
        });
    },

    // ---- 全选/取消全选 ----
    toggleSelectAll: () => {
        set((state) => {
            if (state.selectedIds.size === state.todos.length) {
                return { selectedIds: new Set() };
            }
            return { selectedIds: new Set(state.todos.map((t) => t.id)) };
        });
    },

    // ---- 清除选中 ----
    clearSelection: () => set({ selectedIds: new Set() }),
}));
