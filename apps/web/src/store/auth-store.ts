/**
 * 认证状态管理 (Zustand Store)
 *
 * 学习要点：
 * 1. Zustand 是比 Redux 更轻量的状态管理库
 * 2. 不需要 Provider 包裹、不需要 Reducer/Action 模板代码
 * 3. 直接 import 使用：const user = useAuthStore(s => s.user)
 * 4. 自带 TypeScript 推断，无需额外类型声明
 *
 * 状态流转：
 *   初始 -> checkAuth() -> 已登录/未登录
 *   登录页 -> login() -> 已登录 -> 跳转仪表盘
 *   仪表盘 -> logout() -> 未登录 -> 跳转登录页
 */
import { create } from "zustand";
import type { User } from "@enterprise-todo/shared";
import * as authApi from "@/lib/api-auth";
import { getAccessToken, clearTokens } from "@/lib/api-client";

/** Store 状态类型 */
interface AuthState {
    /** 当前用户信息（null 表示未登录） */
    user: User | null;
    /** 是否正在加载中（初始化检查、登录中等） */
    isLoading: boolean;
    /** 错误信息 */
    error: string | null;
    /** 是否已完成初始化检查 */
    isInitialized: boolean;
}

/** Store 操作类型 */
interface AuthActions {
    /** 登录 */
    login: (email: string, password: string) => Promise<void>;
    /** 注册 */
    register: (email: string, password: string, name: string) => Promise<void>;
    /** 退出登录 */
    logout: () => Promise<void>;
    /** 检查当前认证状态（页面刷新时调用） */
    checkAuth: () => Promise<void>;
    /** 清除错误 */
    clearError: () => void;
}

/**
 * 认证 Store
 *
 * 使用方式：
 *   const user = useAuthStore(state => state.user);
 *   const { login, logout } = useAuthStore();
 */
export const useAuthStore = create<AuthState & AuthActions>((set) => ({
    // ---- 初始状态 ----
    user: null,
    isLoading: false,
    error: null,
    isInitialized: false,

    // ---- 登录 ----
    login: async (email: string, password: string) => {
        set({ isLoading: true, error: null });
        try {
            const data = await authApi.login({ email, password });
            set({ user: data.user, isLoading: false });
        } catch (err: unknown) {
            const message = extractErrorMessage(err, "登录失败");
            set({ error: message, isLoading: false });
            throw err; // 重新抛出，让组件层也能捕获
        }
    },

    // ---- 注册 ----
    register: async (email: string, password: string, name: string) => {
        set({ isLoading: true, error: null });
        try {
            const data = await authApi.register({ email, password, name });
            set({ user: data.user, isLoading: false });
        } catch (err: unknown) {
            const message = extractErrorMessage(err, "注册失败");
            set({ error: message, isLoading: false });
            throw err;
        }
    },

    // ---- 退出登录 ----
    logout: async () => {
        try {
            await authApi.logout();
        } catch {
            // 忽略退出接口错误
        }
        clearTokens();
        set({ user: null });
    },

    // ---- 检查认证状态 ----
    checkAuth: async () => {
        // 如果没有 Token，直接标记为未登录
        const token = getAccessToken();
        if (!token) {
            set({ isInitialized: true, user: null });
            return;
        }

        set({ isLoading: true });
        try {
            const user = await authApi.getCurrentUser();
            set({ user, isLoading: false, isInitialized: true });
        } catch {
            // Token 无效或过期
            clearTokens();
            set({ user: null, isLoading: false, isInitialized: true });
        }
    },

    // ---- 清除错误 ----
    clearError: () => set({ error: null }),
}));

// ============================
// 辅助函数
// ============================

/**
 * 从 Axios 错误中提取用户友好的错误信息
 */
function extractErrorMessage(err: unknown, fallback: string): string {
    if (typeof err === "object" && err !== null && "response" in err) {
        const axiosErr = err as { response?: { data?: { detail?: string } } };
        return axiosErr.response?.data?.detail || fallback;
    }
    return fallback;
}
